from ._anvil_designer import ListFormTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.google.auth, anvil.google.drive
import anvil.users
from anvil_extras import routing
from anvil.js.window import navigator
from anvil_extras.storage import local_storage
import webbrowser

from ...Globals import consts
from ..data import get_items_produtos_atributos, atributos_produtos, remap_produto_list


@routing.route(
    consts.produto_list,
    title=f"Consulta de {consts.produto_plural} | {consts.app_name}",
    full_width_row=True,
)
class ListForm(ListFormTemplate):
    def __init__(self, **properties):
        self.items = {"departamentos": []}
        self.get_filters()
        self.data = get_items_produtos_atributos(
            CodigoGrupo=(
                self.filters["Value"]["CodigoGrupo"] if self.filters["Value"] else None
            ),
        )
        self.show_filters = True
        self.init_components(**properties)
        self.update_carrinho()
        self.produtos = []
        self.refresh_list_running = False
        self.debounce_timer.interval = 0

    def get_filters(self):
        user_prefs = anvil.server.call("get_user_prefs")
        key = consts.produto_list + "_filters"
        self.filters = user_prefs.get(Key=key)
        if not self.filters:
            self.filters = user_prefs.add_row(Key=key, Value={})
        return self.filters

    def form_show(self, **event_args):
        for atributo in [
            "departamentos",
            "classificacoes",
            "marcas",
            "grupos",
            "modelos",
            "materiais",
        ]:
            nome = atributos_produtos[atributo]
            getattr(self, f"multiselect_{atributo}").items = self.data[atributo]
            getattr(self, f"multiselect_{atributo}").selected = self.filters[
                "Value"
            ].get("Codigo" + nome)
        self.inp_ref_complemento.text = self.filters["Value"].get("RefComplemento")
        self.select_max_dias_produto.selected_value = self.filters["Value"].get(
            "MaxDiasProduto"
        )

    def multiselect_grupos_change(self, **event_args):
        self.data = get_items_produtos_atributos(
            CodigoGrupo=self.multiselect_grupos.selected
        )
        empty_option = [("--EM BRANCO--", 0)]
        self.multiselect_modelos.items = empty_option + self.data["modelos"]
        self.multiselect_materiais.items = empty_option + self.data["materiais"]
        self.multiselect_modelos.enabled = bool(len(self.data["modelos"]))
        self.multiselect_materiais.enabled = bool(len(self.data["materiais"]))
        if not self.multiselect_modelos.enabled:
            self.multiselect_modelos.selected = []
        if not self.multiselect_materiais.enabled:
            self.multiselect_materiais.selected = []

    def btn_search_click(self, **event_args):
        self.show_filters = False
        self.card_filters.visible = False
        self.filters["Value"] = {
            "CodigoDepartamento": self.multiselect_departamentos.selected,
            "CodigoClassificacao": self.multiselect_classificacoes.selected,
            "CodigoGrupo": self.multiselect_grupos.selected,
            "CodigoModelo": self.multiselect_modelos.selected,
            "CodigoMaterial": self.multiselect_materiais.selected,
            "CodigoMarca": self.multiselect_marcas.selected,
            "RefComplemento": self.inp_ref_complemento.text.strip(),
            "MaxDiasProduto": self.select_max_dias_produto.selected_value,
        }
        # store filters for user
        produtos = anvil.server.call("get_produtos", filters=self.filters["Value"])
        self.text_search.text = ""
        self.produtos = list(map(remap_produto_list, produtos))
        self.refresh_list()

    def btn_show_filters_click(self, **event_args):
        self.show_filters = not self.show_filters
        self.card_filters.visible = self.show_filters

    def btn_add_click(self, **event_args):
        webbrowser.open(f"{consts.tagone_base_url}/#/produto/")

    def btn_copy_click(self, **event_args):
        """This method is called when the button is clicked"""
        selecionados = local_storage.get(consts.key_selecionados, {})
        codigos = "\n".join([k for k in selecionados.keys() if selecionados[k]])
        navigator.clipboard.writeText(codigos)

    def btn_empty_click(self, **event_args):
        local_storage[consts.key_selecionados] = {}
        self.update_carrinho()

    def update_carrinho(self):
        selecionados = local_storage.get(consts.key_selecionados, {})
        codigos = [k for k in selecionados.keys() if selecionados[k]]
        self.btn_copy.text = f"Copiar carrinho ({len(codigos)})"

    def inp_ref_complemento_pressed_enter(self, **event_args):
        self.btn_search_click()

    def text_search_change(self, **event_args):
        # aciona temporizador
        self.debounce_timer.interval = 0.5

    def refresh_list(self):
        search_text = self.text_search.text.upper().strip()
        search_exp = search_text.split(" ")
        if bool(search_text):

            def show_produto(produto: dict) -> bool:
                for exp in search_exp:
                    if exp not in produto["BuscaProduto"]:
                        return False
                return True

            self.repeating_panel_produtos.items = [
                p for p in self.produtos if show_produto(p)
            ]
        else:
            self.repeating_panel_produtos.items = self.produtos
        self.refresh_data_bindings()

    def debounce_timer_tick(self, **event_args):
        if self.refresh_list_running:
            # nao roda se a tarefa ja estiver em andamento
            return
        self.refresh_list_running = True
        self.refresh_list()
        self.refresh_list_running = False
        # desativa temporizador
        self.debounce_timer.interval = 0
