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
from ...utils.exceptions import (
    NotFoundException,
    NotAuthorisedException,
    NotLoggedInException,
)
from ...Globals import consts
from ...utils.local_cache import prod_atrib_prefix, get_cache
from ..data import get_pedido_grades, get_grade_empresa, get_letra_grade


@routing.route(
    consts.pedido_edit,
    url_keys=["codigo", routing.ANY],
    title=f"{consts.pedido} | {consts.app_name}",
)
class EditForm(EditFormTemplate):
    def __init__(self, **properties):
        self.changed = False
        self.visao = "Empresa"
        self.codigo_pedido = self.url_dict["codigo"]
        self.get_data()
        # self.get_select_data()
        self.init_components(**properties)
        self.select_visao.selected_value = self.visao
        self.inputs = {}

    def get_data(self):
        try:
            if self.codigo_pedido:
                self.item = anvil.server.call("get_pedido", self.codigo_pedido)
                if consts.DEBUG:
                    print("PEDIDO: " + str(self.item))
                self.repeating_panel_1.items = self.item["PedidoProduto"]
                self.repeating_panel_1.empresas = self.item["CodigoEmpresas"].split(";")
                self.repeating_panel_1.grades = get_pedido_grades(self.item)
        except (NotAuthorisedException, NotLoggedInException) as e:
            Notification(str(e), style="danger").show()
            routing.go_back()
        except NotFoundException as e:
            Notification(str(e), style="warning").show()
            routing.set_url_hash(consts.produto_list)

    def get_select_data(self):
        # get data for selects
        self.data = get_items_produtos_atributos(
            CodigoGrupo=self.item["CodigoGrupo"],
            CodigoProdutoTamanhoGrupo=self.item["CodigoProdutoTamanhoGrupo"],
            CodigoProdutoCorGrupo=self.item["CodigoProdutoCorGrupo"],
        )

    def form_show(self, **event_args):
        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoDepartamento",
        #     type="select",
        #     label="Departamento",
        #     options=self.data['departamentos'],
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoClassificacao",
        #     type="select",
        #     label="Classificacao",
        #     options=self.data['classificacoes'],
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoMarca",
        #     type="select",
        #     label="Marca",
        #     options=self.data['marcas'],
        # )
        # self.fields_panel.add_component(row_container, expand=True)

        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoGrupo",
        #     type="select",
        #     label="Grupo",
        #     options=self.data['grupos'],
        #     onchange_fn=self.onchange_requery,
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoModelo",
        #     type="select",
        #     label="Modelo",
        #     options=self.data['modelos'],
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoMaterial",
        #     type="select",
        #     label="Material",
        #     options=self.data['materiais'],
        # )
        # self.fields_panel.add_component(row_container, expand=True)

        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="ReferenciaFabricante",
        #     type="text",
        #     label="Ref. fabricante",
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="Complemento",
        #     type="text",
        #     label="Complemento",
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="Referencias",
        #     type="text_list",
        #     label="Referencias",
        # )
        # self.fields_panel.add_component(row_container, expand=True)

        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="Anotacao",
        #     type="text_area",
        #     label="Anotação",
        # )
        # # self.insert_field(
        # #     container=row_container,
        # #     key="ProdutoAtributoProduto",
        # #     type="multiselect",
        # #     label="Atributos do produto",
        # #     options=self.data['atributos_produto'],
        # # )
        # self.fields_panel.add_component(row_container, expand=True)

        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoProdutoCorGrupo",
        #     type="select",
        #     label="Grupo de cores",
        #     options=self.data['cor_grupos'],
        #     onchange_fn=self.onchange_requery,
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoCor",
        #     type="multi_select",
        #     label="Cores",
        #     options=self.data['cores'],
        # )
        # self.label_cores = Label()
        # row_container.add_component(self.label_cores, expand=True)
        # self.fields_panel.add_component(row_container, expand=True)

        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoProdutoTamanhoGrupo",
        #     type="select",
        #     label="Grupo de tamanhos",
        #     options=self.data['tamanho_grupos'],
        #     onchange_fn=self.onchange_requery,
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="CodigoTamanho",
        #     type="multi_select",
        #     label="Tamanhos",
        #     options=self.data['tamanhos'],
        # )
        # self.label_tamanhos = Label()
        # row_container.add_component(self.label_tamanhos, expand=True)
        # self.fields_panel.add_component(row_container, expand=True)

        # row_container = FlowPanel()
        # self.insert_field(
        #     container=row_container,
        #     key="ValorCusto",
        #     type="number",
        #     label="Valor de custo",
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="DescProduto",
        #     type="number",
        #     label="Desconto produto",
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="PercIpi",
        #     type="number",
        #     label="Desconto produto",
        # )
        # self.insert_field(
        #     container=row_container,
        #     key="ValorVenda",
        #     type="number",
        #     label="Valor de enda",
        # )
        # self.fields_panel.add_component(row_container, expand=True)

        # self.refresh_labels()
        pass

    def insert_field(self, container, onchange_fn=None, **attr):
        input = FormInput(**attr)
        input.value = self.item.get(attr["key"], None)
        input.add_event_handler(
            "validate", onchange_fn if onchange_fn else self.onchange_field
        )
        self.inputs[attr["key"]] = input
        container.add_component(input, expand=True)

    def onchange_requery(self, **event_args):
        self.onchange_field(**event_args)
        self.get_select_data()
        self.inputs["CodigoModelo"].options = self.data["modelos"]
        self.inputs["CodigoMaterial"].options = self.data["materiais"]
        self.inputs["CodigoCor"].options = self.data["cores"]
        self.inputs["CodigoTamanho"].options = self.data["tamanhos"]

    def onchange_field(self, **event_args):
        sender = event_args["sender"]
        self.item[sender.key] = sender.value
        self.changed = True
        self.refresh_labels()

    def refresh_labels(self):
        self.label_cores.text = "\n".join([str(i) for i in self.item["CodigoCor"]])
        self.label_tamanhos.text = "\n".join(
            [str(i) for i in self.item["CodigoTamanho"]]
        )

    def save_button_click(self, **event_args):
        for input in self.inputs:
            self.onchange_field(sender=input)

        print("save clicked: " + str(self.item))

        # error_count = len(self.validation_errors.keys())
        # if error_count > 0:
        #     print(self.validation_errors)
        #     Notification(
        #         "Existem erros de validação. Corrija-os antes de gravar!",
        #         title="Erros de validação",
        #         style="warning",
        #     ).show()
        #     return

        # anvil.server.call('upsert_fornecedor', item=self.item, id=self.codigo_pedido)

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
