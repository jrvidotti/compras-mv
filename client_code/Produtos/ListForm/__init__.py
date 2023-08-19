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
from ...utils import consts
from ...utils.exceptions import NotAuthorisedException, NotLoggedInException
from datetime import datetime, timedelta


@routing.route(consts.produto_list, title=f"Consulta de {consts.produto_plural} | {consts.app_name}", full_width_row=True)
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.items = {
            "departamentos": []
        }
        self.data = anvil.server.call('get_produtos_atributos')
        self.get_filters()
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
        self.multiselect_departamentos.items = [(i['NomeDepartamento'], i['CodigoDepartamento']) for i in self.data['departamentos']]
        self.multiselect_classificacoes.items = [(i['NomeClassificacao'], i['CodigoClassificacao']) for i in self.data['classificacoes']]
        self.multiselect_marcas.items = [(i['NomeMarca'], i['CodigoMarca']) for i in self.data['marcas']]
        self.multiselect_grupos.items = [(i['NomeGrupo'], i['CodigoGrupo']) for i in self.data['grupos']]

        self.multiselect_departamentos.selected = self.filters['Value'].get('CodigoDepartamento')
        self.multiselect_classificacoes.selected = self.filters['Value'].get('CodigoClassificacao')
        self.multiselect_marcas.selected = self.filters['Value'].get('CodigoMarca')
        self.multiselect_grupos.selected = self.filters['Value'].get('CodigoGrupo')
        
        if self.multiselect_grupos.selected and len(self.multiselect_grupos.selected):
            self.multiselect_grupos_change()
            self.multiselect_modelos.selected = self.filters['Value'].get('CodigoModelo')
            self.multiselect_materiais.selected = self.filters['Value'].get('CodigoMaterial')

        self.inp_ref_complemento.text = self.filters['Value'].get('RefComplemento')
        self.select_max_dias_produto.selected_value = self.filters['Value'].get('MaxDiasProduto')

    def multiselect_grupos_change(self, **event_args):
        codigos = self.multiselect_grupos.selected
        if len(codigos) == 1:
            self.data2 = anvil.server.call('get_produtos_modelos_materiais', codigo_grupo=codigos[0])
            modelos = [('--EM BRANCO--', 0)] + [(i['NomeModelo'], i['CodigoModelo']) for i in self.data2['modelos']]
            materiais = [('--EM BRANCO--', 0)] + [(i['NomeMaterial'], i['CodigoMaterial']) for i in self.data2['materiais']]
            self.multiselect_modelos.enabled = True
            self.multiselect_materiais.enabled = True
            self.multiselect_modelos.items = modelos
            self.multiselect_materiais.items = materiais
        else:
            self.multiselect_modelos.enabled = False
            self.multiselect_materiais.enabled = False
            self.multiselect_modelos.items = []
            self.multiselect_materiais.items = []
            self.multiselect_modelos.selected = []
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


