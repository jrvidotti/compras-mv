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


@routing.route(consts.produto_list, title=f"Consulta de {consts.produto_plural} | {consts.app_name}")
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.items = {
            "departamentos": []
        }
        self.data = anvil.server.call('get_produtos_atributos')
        self.init_components(**properties)

    def form_show(self, **event_args):
        self.multiselect_departamentos.items = [(i['NomeDepartamento'], i['CodigoDepartamento']) for i in self.data['departamentos']]
        self.multiselect_classificacoes.items = [(i['NomeClassificacao'], i['CodigoClassificacao']) for i in self.data['classificacoes']]
        self.multiselect_marcas.items = [(i['NomeMarca'], i['CodigoMarca']) for i in self.data['marcas']]
        self.multiselect_grupos.items = [(i['NomeGrupo'], i['CodigoGrupo']) for i in self.data['grupos']]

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

    def btn_search_click(self, **event_args):
        filters = {
            'CodigoDepartamento': self.multiselect_departamentos.selected, 
            'CodigoClassificacao': self.multiselect_classificacoes.selected, 
            'CodigoGrupo': self.multiselect_grupos.selected, 
            'CodigoModelo': self.multiselect_modelos.selected, 
            'CodigoMaterial': self.multiselect_materiais.selected, 
            'CodigoMarca': self.multiselect_marcas.selected, 
        }
        # storeValue('filtersConsultaProduto', filters)
        filterStr = ''
        for key in filters.keys():
            if len(filters[key]) > 0:
                filterStr += f' and {key} in (${filters["key"]})'
        search_text = self.inp_ref_complemento.text.strip()
        if search_text:
        	filterStr += f" and (contains(ReferenciaFabricante,'{search_text}') "
        	filterStr += f"or Referencias/any(ref: contains(ref/ReferenciaProduto,'{search_text}')) "
        	filterStr += f"or (contains(Complemento,'{search_text}')))"
        # if (filters.MaxDiasProduto) {
        # 	let maxData = moment().add(-filters.MaxDiasProduto, 'days').toISOString().split('T')[0]
        # 	filterStr += " and (DataCriacao ge ${maxData} or ProdutoCompra/DataUltimaCompra ge ${maxData})"
        # }
        # return listProduto.run({filters: filterStr})

