from ._anvil_designer import ListFormTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from anvil_extras import routing
from ...Globals import consts
# from ...Globals.DataRow import ValidationErrors
from ...Globals.exceptions import NotAuthorisedException, NotLoggedInException

# from tabulator.Tabulator import Tabulator


@routing.route(consts.fornecedor_list, title=f"{consts.fornecedor_plural} | {consts.app_name}")
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.get_data()
        self.init_components(**properties)

        # self.tabulator_1.langs = {
        #     "default": {
        #         "columns": {
        #             "name": "Nom",
        #             "progress": "Progression",
        #             "gender": "Genre",
        #             "rating": "Évaluation",
        #             "col": "Couleur",
        #             "dob": "Date de Naissance",
        #         },
        #         "pagination": {
        #             "first": "Premier",
        #             "first_title": "Première Page",
        #             "last": "Dernier",
        #             "last_title": "Dernière Page",
        #             "prev": "Précédent",
        #             "prev_title": "Page Précédente",
        #             "next": "Suivant",
        #             "next_title": "Page Suivante",
        #             "all": "Toute",
        #         },
        #     },
        # }
        # self.tabulator_1.set_locale('fr')

        f1 = anvil.server.call("fornecedor_get", 1)
        try:
            print(f1.validate())
        except ValidationErrors as e:
            print(e)
            raise e

    def get_data(self):
        self.items = []
        try:
            self.items = anvil.server.call("get_client_fornecedores").search()
        except (NotAuthorisedException, NotLoggedInException) as e:
            print(e)
            Notification(str(e), style="danger").show()
            routing.go_back()

    def form_show(self, **event_args):
        self.repeating_panel_1.items = self.items

    def btn_add_fornecedor_click(self, **event_args):
        routing.set_url_hash(f"{consts.fornecedor_edit}?id=", load_from_cache=False)
        routing.remove_from_cache(f"{consts.fornecedor_edit}?id=")
