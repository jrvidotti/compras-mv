from ._anvil_designer import EditFormTemplate
from anvil import *
import anvil.server
from anvil_extras import routing
from ...utils.nested_dict import nested_dict
from ...schemas import schema_fornecedor, inputs_fornecedor
from ...utils.form_builder import form_builder

@routing.route(
    "fornecedor", url_keys=["id", routing.ANY], title="Fornecedor | Compras MV"
)
class EditForm(EditFormTemplate):
    def __init__(self, **properties):
        self.changed = False
        self.item = {}
        if self.url_dict["id"]:
            self.item = anvil.server.call(
                "get_fornecedores",
                params={"filter": {"_id": self.url_dict["id"]}},
                one=True,
            )
            if not self.item:
                Notification(f"Fornecedor não encontrado!", style="danger")
                routing.set_url_hash(
                    "fornecedores", replace_current_url=True, load_from_cache=False
                )
                return
        self.item = nested_dict(self.item)
        self.init_components(**properties)

        # build form and store output fields in self.inputs
        self.inputs = form_builder(
            container=self.fields_panel,
            inputs=inputs_fornecedor,
            validate_event=self.validate_field,
            initial_data=self.item,
        )
        self.validation_errors = {}
        # print(self.inputs)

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
        url = "fornecedores"
        routing.set_url_hash(url, load_from_cache=False)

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

        anvil.server.call("upsert_fornecedores", data=self.item)
        self.changed = False
        self.btn_back_click()

    def validate_field(self, **event_args):
        sender = event_args["sender"]
        key_path = sender.key.split(".")

        # handle composite keys like "section.title"
        schema = schema_fornecedor
        for k in key_path:
            if schema.__class__.__name__ == "ZodList":
                print(list(schema))
                return
            else:
                schema = schema.shape[k]

        result = schema.safe_parse(sender.value)
        self.item.set_value(sender.key, result.data)

        if result.error:
            self.validation_errors[sender.key] = result.error
        else:
            if sender.key in self.validation_errors:
                del self.validation_errors[sender.key]
        sender.error = result.error
        self.changed = True

