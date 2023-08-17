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

    def multiselect_marcas_change(self, **event_args):
        pass
        # anvil.server.call('get_produtos_atributos')



