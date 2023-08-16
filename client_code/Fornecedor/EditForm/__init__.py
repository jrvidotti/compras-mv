from ._anvil_designer import EditFormTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from anvil_extras import routing
from ...utils.nested_dict import NestedDict
from ..schemas import schemas
from ..form_configs import form_configs
from ...utils.form_builder import form_builder
from ...utils.auth import NotAuthorisedException, NotLoggedInException
from ...utils.exceptions import NotFoundException
from ...utils import consts

@routing.route(
    consts.fornecedor_edit, url_keys=["id", routing.ANY], title="Fornecedor | Compras MV"
)
class EditForm(EditFormTemplate):
    def __init__(self, **properties):
        self.changed = False
        self.item_id = self.url_dict["id"]
        self.get_data()
        self.init_components(**properties)

    def get_data(self):
        self.item = {}
        try:
            if self.item_id:
                self.item = anvil.server.call('get_fornecedor_by_id', id=self.item_id)
        except (NotAuthorisedException, NotLoggedInException) as e:
            Notification(str(e), style="danger").show()
            routing.go_back()
        except NotFoundException as e:
            Notification(str(e), style="warning").show()
            routing.set_url_hash(consts.fornecedor_list)

    def form_show(self, **event_args):
        # build form and store output fields in self.inputs
        self.inputs = form_builder(
            container=self.fields_panel,
            form_config=form_configs[consts.fornecedor],
            validate_event=self.validate_field,
            initial_data=self.item,
        )
        self.validation_errors = {}
    
    def validate_field(self, **event_args):
        sender = event_args["sender"]

        # handle nested schemas like in "section.title"
        key_path = sender.key.split(".")
        schema = schemas[consts.fornecedor]
        for k in key_path:
            schema = schema.shape[k]

        # validate value against schema
        result = schema.safe_parse(sender.value)

        # set item value with cleaned data
        self.item = dict(self.item)
        self.item[sender.key] = result.data

        # remember validation errors to prevent saving
        if result.error:
            self.validation_errors[sender.key] = result.error
        else:
            if sender.key in self.validation_errors:
                del self.validation_errors[sender.key]

        # display error message in field
        sender.error = result.error

        self.changed = True

    def save_button_click(self, **event_args):
        for input in self.inputs:
            self.validate_field(sender=input)

        error_count = len(self.validation_errors.keys())
        if error_count > 0:
            print(self.validation_errors)
            Notification(
                "Existem erros de validação. Corrija-os antes de gravar!",
                title="Erros de validação",
                style="warning",
            ).show()
            return

        anvil.server.call('upsert_fornecedor', item=self.item, id=self.item_id)
        self.changed = False
        routing.set_url_hash(consts.fornecedor_list, load_from_cache=False)

    def before_unload(self):
        if self.changed:
            r = confirm(
                "Gostaria de salvar as mudanças?",
                buttons=[("Sim", "S"), ("Não", "N"), ("Cancelar", "C")],
            )
            if r == "C":
                # stop unload
                return True
            if r == "S":
                self.save_button_click()
            if r == "N":
                self.btn_back_click()
                
    def btn_back_click(self, **event_args):
        routing.set_url_hash(consts.fornecedor_list)

