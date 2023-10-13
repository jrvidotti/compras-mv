from ._anvil_designer import PreCadastroFormTemplate
import anvil.server
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import routing
from anvil_extras.storage import local_storage

from ...Globals import consts, tabulator_utils
from ..data import get_items_produtos_atributos, get_grupo_modelos, get_grupo_materiais, atributos_produtos, remap_produto_list
from tabulator.Tabulator import row_selection_column

def list_tuple_to_dict(lst):
    return [{'label': t[0], 'value': t[1]} for t in lst]


@routing.route(consts.produto_pre, title=f"Pré-cadastro de {consts.produto_plural} | {consts.app_name}", full_width_row=True)
class PreCadastroForm(PreCadastroFormTemplate):    
    def __init__(self, **properties):
        ### default options for tabulators
        self.lookup_params = {
            "valuesLookup": self.values_lookup, 
            "sort": "asc", 
            "autocomplete": True, 
            "allowEmpty": False, 
            "listOnEmpty": True, 
            "clearable": True,
            "placeholderEmpty": "Nenhum item encontrado",
        }
        self.col_attrs = {"vertAlign": "middle"}
        self.lookup_attrs = {"editor": "list", "formatter": self.cell_fmt, "editorParams": self.lookup_params, **self.col_attrs}
        self.btn_attrs = {'width': 40, 'hoz_align': "center", "headerSort": False, **self.col_attrs}

        self.last_id = 0
        self.select_carrinho.selected_value = self.select_carrinho.items[0]
        self.key_carrinho = lambda: f'{consts.key_produtos_cadastro}-{self.select_carrinho.selected_value}'

        self.init_components(**properties)
        
        self.load_data()
        self.format_tabulator()

        self.select_departamento.items = self.data.departamentos
        self.select_classificacao.items = self.data.classificacoes
        self.select_grupo.items = self.data.grupos
        self.select_marca.items = self.data.marcas        
        self.select_grupo_change()
        self.format_tab_pesquisa()        
    
    def load_data(self):
        print('load data')
        self.data = get_items_produtos_atributos()
        self.data.grupo_modelos = get_grupo_modelos()
        self.data.grupo_materiais = get_grupo_materiais()

    def load_produtos(self):
        print('load produtos')
        produtos = local_storage.get(self.key_carrinho(), [])
        self.last_id = max([p.get('id') or 0 for p in produtos] + [0]) or 0
        self.tabulator.replace_data(produtos)
    
    def form_show(self, **event_args):
        if self.tabs_1.active_tab_index == 1:
            self.tabulator.on("tableBuilt", self.load_produtos)
        elif self.tabs_1.active_tab_index == 0:
            pass
            # for atributo in ["departamentos", "classificacoes", "marcas", "grupos"]:
            #     nome = atributos_produtos[atributo]
            #     getattr(self, f"select_{atributo}").items = self.data[atributo]
                # getattr(self, f"select_{atributo}").selected = self.filters["Value"].get("Codigo" + nome)
                

    def tabs_1_tab_click(self, **event_args):
        self.form_show()
        self.panel_pesquisa.visible = self.tabs_1.active_tab_index == 0
        self.panel_carrinho.visible = self.tabs_1.active_tab_index == 1

    def btn_add_click(self, **event_args):
        self.last_id += 1
        self.tabulator.add_row({'id': self.last_id}, False)

    def btn_remove_click(self, **event_args):
        self.enable_buttons([])
        selected_indexes = [r.get_index() for r in self.tabulator.get_selected_rows()]
        self.tabulator.delete_row(selected_indexes)        
        self.enable_buttons(self.tabulator.get_selected_data())
        self.save_data([])

    def btn_create_click(self, **event_args):
        self.enable_buttons([])
        selected_data = self.tabulator.get_selected_data()
        data = self.tabulator.get_data()
        for r in selected_data:
            i = next(iter([i for i, e in enumerate(data) if e['id'] == r['id']]))
            try:
                resp = anvil.server.call('upsert_produto', r)
                print(resp)
                resp['id'] = r['id']
                resp['ValorCusto'] = r['ValorCusto']
                resp['ValorVenda'] = r['ValorVenda']
                data[i] = resp
                self.tabulator.replace_data(data)
                self.save_data(data)
            except Exception as e:
                routing.alert(e.message, title='Erro ao gravar produto', role='error')
                self.enable_buttons(self.tabulator.get_selected_data())
                return
        self.enable_buttons(self.tabulator.get_selected_data())        
                
    def enable_buttons(self, selected_data):
        # enable/disable remove button if there is a selected row
        some_row_is_selected = bool(len(selected_data))
        self.btn_remove.enabled = some_row_is_selected
        # enable/disable create button if there is a selected row and any of it not have a CodigoProduto set
        some_row_has_not_codigo = len([r for r in selected_data if not r.get('CodigoProduto')])
        self.btn_create.enabled = some_row_is_selected and some_row_has_not_codigo

    def save_data(self, data = None):
        # store data locally in the browser
        if not data:
            data = self.tabulator.get_data()
        produtos = [dict(r) for r in data]
        print('save_data')
        print(produtos)
        local_storage[self.key_carrinho()] = produtos

    ### helper functions
    def get_source(self, cell):
        print(cell)
        field = cell.getField()
        if field in ['CodigoModelo', 'CodigoMaterial']:
            row = cell.getData()
            grupo = row.get('CodigoGrupo')

        if field == 'CodigoDepartamento':
            src = self.data.departamentos
        elif field == 'CodigoClassificacao':
            src = self.data.classificacoes
        elif field == 'CodigoGrupo':
            src = self.data.grupos
        elif field == 'CodigoMarca':
            src = self.data.marcas
        elif field == 'CodigoProdutoTamanhoGrupo':
            src = self.data.tamanho_grupos
        elif field == 'CodigoProdutoCorGrupo':
            src = self.data.cor_grupos
        elif field == 'CodigoModelo':
            src = self.data.grupo_modelos.get(grupo, [])
        elif field == 'CodigoMaterial':
            src = self.data.grupo_materiais.get(grupo, [])
        else:
            raise Exception(f'Lista para campo {field} não encontrada')
        return src

    def values_lookup(self, cell, _):
        src = self.get_source(cell)
        return list_tuple_to_dict(src)

    ### custom formatters
    def cell_fmt(self, cell):
        src = self.get_source(cell)
        value = cell.get_value()
        filtered = [item for item in src if item[1] == value]
        return filtered[0][0] if len(filtered) else None

    def fmt_link_codigo(self, cell):
        value = cell.get_value()
        if value:
            return f"""
                <a target='_blank' href='https://modaverao.tagone.com.br/#/produto/{value}'>
                    <span style='color:#3FB449; font-weight:bold;'>
                        {value}
                    </span>
                </a>""" 
        return None        
    
    ### click events
    def clone_click(self, e, cell):
        row = cell.get_row()
        data = dict(row.get_data())
        del data['CodigoProduto']
        data['ReferenciaFabricante'] = (data['ReferenciaFabricante'] or '') + '!'
        self.last_id += 1
        data['id'] = self.last_id
        self.tabulator.add_row(data, False, row.getIndex())

    ### search
    def btn_search_click(self, **event_args):
        self.filters = {
            "CodigoDepartamento": self.select_departamento.selected_value,
            "CodigoClassificacao": self.select_classificacao.selected_value,
            "CodigoGrupo": self.select_grupo.selected_value,
            "CodigoModelo": self.select_modelo.selected_value,
            "CodigoMaterial": self.select_material.selected_value,
            "CodigoMarca": self.select_marca.selected_value,
            # "RefComplemento": self.inp_ref_complemento.text.strip(),
            # "MaxDiasProduto": self.select_max_dias_produto.selected_value,
        }
        # store filters for user
        produtos = anvil.server.call("get_produtos", filters=self.filters)
        print(produtos)

    def select_grupo_change(self, **event_args):
        grupo = self.select_grupo.selected_value
        self.select_modelo.items = self.data.grupo_modelos.get(grupo, [])
        self.select_material.items = self.data.grupo_materiais.get(grupo, [])
        self.select_modelo.enabled = bool(grupo)
        self.select_material.enabled = bool(grupo)
    
    def format_tab_pesquisa(self):
        ### tabulator options
        self.tab_pequisa.options["layout"] = "fitDataFill"
        self.tab_pequisa.options["row_height"] = 40
        self.tab_pequisa.options["langs"] = tabulator_utils.extra_langs

        ### column definitions
        # header_filter_attrs = {"header_filter": "list", "header_filterParams": self.lookup_params, **self.lookup_attrs}
        header_filter_attrs = {**self.lookup_attrs}
        self.tab_pequisa.columns = [
            row_selection_column,
            {"title": "Código", "field": "CodigoProduto", "minWidth": 80, "formatter": self.fmt_link_codigo, **self.col_attrs},
            {"title": "Departamento", "field": "CodigoDepartamento", "minWidth": 120, **header_filter_attrs},
            {"title": "Classificação", "field": "CodigoClassificacao", "minWidth": 120, **header_filter_attrs},
            {"title": "Grupo", "field": "CodigoGrupo", "minWidth": 120, **header_filter_attrs},
            {"title": "Modelo", "field": "CodigoModelo", "minWidth": 120, **self.lookup_attrs},
            {"title": "Material", "field": "CodigoMaterial", "minWidth": 120, **self.lookup_attrs},
            {"title": "Marca", "field": "CodigoMarca", "minWidth": 150, **header_filter_attrs},
            {"title": "Ref.fabricante", "field": "ReferenciaFabricante", "minWidth": 120, "editor": True, "headerFilter": "input", **self.col_attrs},
            {"title": "Complemento", "field": "Complemento", "minWidth": 120, "editor": True, **self.col_attrs}
        ]

        ### table events
        # self.tab_pequisa.on("row_selection_changed", lambda data, rows: self.enable_buttons(data))
        self.tab_pequisa.on("table_built", lambda: self.tab_pequisa.setLocale("pt-br"))
    
    def format_tabulator(self):
        ### tabulator options
        self.tabulator.options["layout"] = "fitDataFill"
        self.tabulator.options["row_height"] = 40
        self.tabulator.options["langs"] = tabulator_utils.extra_langs

        ### column definitions
        self.tabulator.columns = [
            row_selection_column,
            {"title": "Código", "field": "CodigoProduto", "minWidth": 80, "formatter": self.fmt_link_codigo, **self.col_attrs},
            {"title": "Departamento", "field": "CodigoDepartamento", "minWidth": 120, **self.lookup_attrs},
            {"title": "Classificação", "field": "CodigoClassificacao", "minWidth": 120, **self.lookup_attrs},
            {"title": "Grupo", "field": "CodigoGrupo", "minWidth": 120, **self.lookup_attrs},
            {"title": "Modelo", "field": "CodigoModelo", "minWidth": 120, **self.lookup_attrs},
            {"title": "Material", "field": "CodigoMaterial", "minWidth": 120, **self.lookup_attrs},
            {"title": "Marca", "field": "CodigoMarca", "minWidth": 150, **self.lookup_attrs},
            {"title": "Ref.fabricante", "field": "ReferenciaFabricante", "minWidth": 120, "editor": True, **self.col_attrs},
            {"title": "Complemento", "field": "Complemento", "minWidth": 120, "editor": True, **self.col_attrs},
            {"title": "Custo", "field": "ValorCusto", "minWidth": 80, "editor": "number", **self.col_attrs},
            {"title": "Preço", "field": "ValorVenda", "minWidth": 80, "editor": "number", **self.col_attrs},
            {"title": "Grupo tamanho", "field": "CodigoProdutoTamanhoGrupo", "minWidth": 150, **self.lookup_attrs},
            {"title": "Grupo cor", "field": "CodigoProdutoCorGrupo", "minWidth": 120, **self.lookup_attrs},
            {"title": "Anotação", "field": "Anotacao", "minWidth": 200, "editor": "textarea", "editorParams": {"verticalNavigation": "editor"}, **self.col_attrs},
            {'formatter': lambda cell: consts.clone_icon, 'cell_click': self.clone_click, "frozen": "right", **self.btn_attrs},
        ]

        ### table events
        self.tabulator.on("row_selection_changed", lambda data, rows: self.enable_buttons(data))
        self.tabulator.on("table_built", lambda: self.tabulator.setLocale("pt-br"))
        self.tabulator.on("data_changed", lambda data: self.save_data(data))

        def cell_edited(cell):
            # clear modelo and material when changing grupo
            if cell.get_field() == "CodigoGrupo":
                cell.get_row().update({"CodigoModelo": None, "CodigoMaterial": None})            
        self.tabulator.on("cell_edited", cell_edited)

