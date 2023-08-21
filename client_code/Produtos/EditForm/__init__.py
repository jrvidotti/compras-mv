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
# from ..schemas import schemas
# from ..form_configs import form_configs
# from ...utils.form_builder import form_builder
from ...utils.form_builder.FormInput import FormInput
from ...utils.exceptions import NotFoundException, NotAuthorisedException, NotLoggedInException
from ...utils import consts
from ...utils.local_cache import prod_atrib_prefix, get_cache
from ..data import get_items_produtos_atributos, atributos_produtos

@routing.route(consts.produto_edit, url_keys=["codigo", routing.ANY], title=f"{consts.produto} | {consts.app_name}")
class EditForm(EditFormTemplate):
    def __init__(self, **properties):
        self.changed = False
        self.codigo_produto = self.url_dict["codigo"]
        # print(get_cache(prod_atrib_prefix, 'departamentos'))
        # print(get_cache(prod_atrib_prefix, 'classificacoes'))
        self.get_data()
        self.init_components(**properties)
        self.inputs = []

    def get_data(self):
        self.item = {}
        try:
            if self.codigo_produto:
                self.item_original = anvil.server.call('get_produto_by_codigo', self.codigo_produto)
                self.item = remap_produto_edit(self.item_original)
                print('Produto encontrado: ' + str(self.item))
        except (NotAuthorisedException, NotLoggedInException) as e:
            Notification(str(e), style="danger").show()
            routing.go_back()
        except NotFoundException as e:
            Notification(str(e), style="warning").show()
            routing.set_url_hash(consts.produto_list)

        # get data for selects
        self.data = get_items_produtos_atributos(
            CodigoGrupo = self.item['CodigoGrupo'],
            CodigoProdutoTamanhoGrupo = self.item['CodigoProdutoTamanhoGrupo'],
            CodigoProdutoCorGrupo = self.item['CodigoProdutoCorGrupo'],
        )

    def form_show(self, **event_args):
        row_container = FlowPanel()
        self.insert_field(
            container=row_container, 
            key="CodigoDepartamento",
            type="select",
            label="Departamento",
            options=self.data['departamentos'],
        )
        
        # # build form and store output fields in self.inputs
        # self.inputs = form_builder(
        #     container=self.fields_panel,
        #     form_config=form_configs[consts.fornecedor],
        #     validate_event=self.validate_field,
        #     initial_data=self.item,
        # )
        # self.validation_errors = {}

    def new_row(self, container):
        container.add_component()
    
    def insert_field(self, container, **attr):
        input = FormInput(**attr)
        input.value = self.item.get(key, None)
        input.add_event_handler("validate", validate_field)
        self.inputs[key] = input
        container.add_component(input)
    
    def validate_field(self, **event_args):
        sender = event_args["sender"]

        # # handle nested schemas like in "section.title"
        # key_path = sender.key.split(".")
        # schema = schemas[consts.fornecedor]
        # for k in key_path:
        #     schema = schema.shape[k]

        # # validate value against schema
        # result = schema.safe_parse(sender.value)

        # # set item value with cleaned data
        # self.item = dict(self.item)
        # self.item[sender.key] = result.data

        # # remember validation errors to prevent saving
        # if result.error:
        #     self.validation_errors[sender.key] = result.error
        # else:
        #     if sender.key in self.validation_errors:
        #         del self.validation_errors[sender.key]

        # display error message in field
        # sender.error = result.error

        self.item[sender.key] = sender.value
        self.changed = True

    def save_button_click(self, **event_args):
        for input in self.inputs:
            self.validate_field(sender=input)

        print('save clicked: ' + str(self.item))

        # error_count = len(self.validation_errors.keys())
        # if error_count > 0:
        #     print(self.validation_errors)
        #     Notification(
        #         "Existem erros de validação. Corrija-os antes de gravar!",
        #         title="Erros de validação",
        #         style="warning",
        #     ).show()
        #     return

        # anvil.server.call('upsert_fornecedor', item=self.item, id=self.codigo_produto)
    
        self.changed = False
        routing.set_url_hash(consts.produto_list, load_from_cache=False)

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
        routing.set_url_hash(consts.produto_list)
        
        


