from ._anvil_designer import ListFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import routing
from datetime import datetime, timedelta
from ...utils import consts
from ...utils.exceptions import NotAuthorisedException, NotLoggedInException
from ...utils.local_cache import prod_atrib_prefix, get_cache

atributos_produtos = {
    'departamentos': 'Departamento', 
    'classificacoes': 'Classificacao', 
    'marcas': 'Marca', 
    'tamanho_grupos': 'ProdutoTamanhoGrupo', 
    'cor_grupos': 'ProdutoCorGrupo', 
    'grupos': 'Grupo',
    'modelos': 'Modelo',
    'materiais': 'Material',
    'tamanhos': 'Tamanho',
    'cores': 'Cor',
}  
    
def first_if_list(the_var):
    if type(the_var) == list and len(the_var):
        the_var = the_var[0]
    return the_var

def get_items_produtos_atributos(CodigoGrupo = None, CodigoProdutoTamanhoGrupo = None, CodigoProdutoCorGrupo = None, **filters):
    CodigoGrupo = first_if_list(CodigoGrupo)
    CodigoProdutoTamanhoGrupo = first_if_list(CodigoProdutoTamanhoGrupo)
    CodigoProdutoCorGrupo = first_if_list(CodigoProdutoCorGrupo)

    # 1st step: gather raw data
    atributos = ['departamentos', 'classificacoes', 'marcas', 'grupos', 'tamanho_grupos', 'cor_grupos']
    data = {atributo: get_cache(prod_atrib_prefix, atributo) for atributo in atributos}
    print(data['cor_grupos'])
    
    grupo = next(filter(lambda g: g['CodigoGrupo'] == CodigoGrupo, data['grupos']), None)
    data['modelos'] = [r['Modelo'] for r in grupo['ModeloGrupo']] if grupo else []
    data['materiais'] = [r['Material'] for r in grupo['MaterialGrupo']] if grupo else []

    tamanho_grupo = next(filter(lambda g: g['CodigoProdutoTamanhoGrupo'] == CodigoProdutoTamanhoGrupo, data['tamanho_grupos']), None)
    data['tamanhos'] = tamanho_grupo['ProdutoTamanho'] if tamanho_grupo else []
    
    cor_grupo = next(filter(lambda g: g['CodigoProdutoCorGrupo'] == CodigoProdutoCorGrupo, data['cor_grupos']), None)
    data['cores'] = tamanho_grupo['CorGrupo'] if tamanho_grupo else []

    # 2nd step: convert raw data into select items tuples
    atributos += ['modelos', 'materiais', 'tamanhos', 'cores'] 
    items = {}
    for atributo in atributos:
        items[atributo] = []
        for i in data[atributo]:
            nome = atributos_produtos[atributo]
            item = (i['Nome'+nome], i['Codigo'+nome])
            items[atributo].append(item)
    return items

@routing.route(consts.produto_list, title=f"Consulta de {consts.produto_plural} | {consts.app_name}", full_width_row=True)
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.items = {
            "departamentos": []
        }
        self.get_filters()
        self.data = get_items_produtos_atributos(codigo_grupo=self.filters['Value']['CodigoGrupo'])
        self.show_filters = True
        self.init_components(**properties)

    def get_filters(self):
        user_prefs = anvil.server.call('get_user_prefs')
        key = consts.produto_list + "_filters"
        self.filters = user_prefs.get(Key=key)
        if not self.filters:
            self.filters = user_prefs.add_row(Key=key, Value={})
        return self.filters
        
    def form_show(self, **event_args):
        for atributo in ['departamentos', 'classificacoes', 'marcas', 'grupos', 'modelos', 'materiais'] :
            nome = atributos_produtos[atributo]
            getattr(self, f'multiselect_{atributo}').items = self.data[atributo]
            getattr(self, f'multiselect_{atributo}').selected = self.filters['Value'].get('Codigo'+nome)            
        self.inp_ref_complemento.text = self.filters['Value'].get('RefComplemento')
        self.select_max_dias_produto.selected_value = self.filters['Value'].get('MaxDiasProduto')

    def multiselect_grupos_change(self, **event_args):
        self.data = get_items_produtos_atributos(codigo_grupo=self.multiselect_grupos.selected)
        empty_option = [('--EM BRANCO--', 0)]
        self.multiselect_modelos.items = empty_option + self.data['modelos']
        self.multiselect_materiais.items = empty_option + self.data['materiais']
        self.multiselect_modelos.enabled = bool(len(self.data['modelos']))
        self.multiselect_materiais.enabled = bool(len(self.data['materiais']))
        if not self.multiselect_modelos.enabled:
            self.multiselect_modelos.selected = []
        if not self.multiselect_materiais.enabled:            
            self.multiselect_materiais.selected = []
    
    def remap_produto(self, produto):
        grupo_modelo_material = produto["Grupo"]["NomeGrupo"]
        if produto["Modelo"]:
            grupo_modelo_material += " " + produto["Modelo"]["NomeModelo"]
        if produto["Material"]:
            grupo_modelo_material += " " + produto["Material"]["NomeMaterial"]
        refs = produto["ReferenciaFabricante"]
        if produto["Referencias"] and len(produto["Referencias"]):
            for ref in produto["Referencias"]:
                refs += " " + ref["ReferenciaProduto"]
        anexo_padrao = [a for a in produto["Anexo"] if a["Padrao"]]
        imagem = anexo_padrao[0]["Thumb"] if len(anexo_padrao) else None
        return {
            "CodigoProduto": produto["CodigoProduto"],
            "DepartamentoClassificacao": produto["Departamento"]["NomeDepartamento"] + "\n" + produto["Classificacao"]["NomeClassificacao"],
            "GrupoModeloMaterial": grupo_modelo_material,
            "Marca": produto["Marca"]["NomeMarca"],
            "RefComplemento": refs + "\n" + produto["Complemento"],
            "Imagem": imagem,
            "ProdutoCompleto": produto
        }
    
    def btn_search_click(self, **event_args):
        self.show_filters = False
        self.card_filters.visible = False
        self.filters['Value'] = {
            'CodigoDepartamento': self.multiselect_departamentos.selected, 
            'CodigoClassificacao': self.multiselect_classificacoes.selected, 
            'CodigoGrupo': self.multiselect_grupos.selected, 
            'CodigoModelo': self.multiselect_modelos.selected, 
            'CodigoMaterial': self.multiselect_materiais.selected, 
            'CodigoMarca': self.multiselect_marcas.selected, 
            'RefComplemento': self.inp_ref_complemento.text.strip(),
            'MaxDiasProduto': self.select_max_dias_produto.selected_value,            
        }
        # store filters for user
        produtos = anvil.server.call('get_produtos', filters=self.filters['Value'])
        self.repeating_panel_produtos.items = list(map(self.remap_produto, produtos))
        print(self.repeating_panel_produtos.items)

    def btn_show_filters_click(self, **event_args):
        self.show_filters = not self.show_filters
        self.card_filters.visible = self.show_filters



