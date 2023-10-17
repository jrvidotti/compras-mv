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
from anvil_extras.storage import indexed_db
import json
from datetime import datetime
from anvil.js.window import document 
JsProxyType = type(document)

from ...Globals import consts, tabulator_utils, AttributeDict
from ..data import get_items_produtos_atributos, get_grupo_modelos, get_grupo_materiais, atributos_produtos, remap_produto_list
from tabulator.Tabulator import row_selection_column

key_products = "produtos-dados-cadastro"
key_carts = 'product-carts'
key_new = 'new-product'
cart_data_store = indexed_db.create_store('carts-data')
cart_products_store = indexed_db.create_store('carts-products')
tabulator_options = {
    "layout": "fitDataFill",
    "row_height": 60,
    "langs": tabulator_utils.extra_langs,
    "pagination": False,
}

def list_tuple_to_dict(lst):
    return [{'label': t[0], 'value': t[1]} for t in lst]

def cart_index(id):
    index = next(iter([i for cart, i in enumerate(self.carts) if cart.id == id]))
    return index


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
        self.col_attrs = {"vertAlign": "middle", 'editable': self.cell_editable}
        self.lookup_attrs = {"editor": "list", "formatter": self.cell_fmt, "editorParams": self.lookup_params, **self.col_attrs}
        self.btn_attrs = {'width': 40, 'hoz_align': "center", "headerSort": False, **self.col_attrs}

        self.last_id = 0
        self.init_components(**properties)
        
        self.load_data()
        self.format_tab_cart()

        self.select_departamento.items = self.data.departamentos
        self.select_classificacao.items = self.data.classificacoes
        self.select_grupo.items = self.data.grupos
        self.select_marca.items = self.data.marcas        
        self.select_grupo_change()
        self.format_tab_search()

    def load_cart(self):
        # 
        if not len(cart_data_store):
            self.new_cart()
        self.select_carrinho.items = [(c[1], c[0]) for c in cart_data_store.items()]

        cart_id = self.select_carrinho.selected_value
        if not cart_id:
            cart_id = list(cart_data_store)[-1]
            self.select_carrinho.selected_value = cart_id
        produtos = cart_products_store.get(cart_id, [])
        print(produtos)
        self.last_id = max([p.get('id') or 0 for p in produtos] + [0]) or 0
        self.tab_cart.replace_data(produtos)

    def new_cart(self):
        now = datetime.now()
        id = f'{key_products}-{now.isoformat()}'
        cart_data_store[id] = now.strftime("NOVO CARRINHO %d/%m %H:%M")
        return id
    
    def select_carrinho_change(self, **event_args):
        self.load_cart()

    def btn_cart_add_click(self, **event_args):
        cart_id = self.new_cart()
        self.select_carrinho.selected_value = cart_id
        self.load_cart()
    
    def btn_cart_remove_click(self, **event_args):        
        if len(self.tab_cart.get_data()):
            c = confirm("Existem produtos no carrinho. Tem certeza que deseja removê-lo?")
            if not c:
                return

        cart_id = self.select_carrinho.selected_value
        del cart_products_store[cart_id]
        del cart_data_store[cart_id]
        self.load_cart()

    def btn_cart_edit_click(self, **event_args):
        cart_id = self.select_carrinho.selected_value
        name = cart_data_store[cart_id]
        t = TextBox(placeholder="Nome do carrinho", text=name)
        alert(content=t,
            title="Informe o nome do carrinho")
        if t.text:
            cart_data_store[cart_id] = t.text
            self.load_cart()
    
    def load_data(self):
        print('load data')
        self.data = get_items_produtos_atributos()
        self.data.grupo_modelos = get_grupo_modelos()
        self.data.grupo_materiais = get_grupo_materiais()

    def load_produtos(self):
        pass
    
    def form_show(self, **event_args):
        self.tab_cart.on("tableBuilt", self.load_cart)

    def tabs_1_tab_click(self, **event_args):
        self.form_show()
        self.panel_pesquisa.visible = self.tabs_1.active_tab_index == 0
        self.panel_carrinho.visible = self.tabs_1.active_tab_index == 1

    def btn_add_click(self, **event_args):
        self.last_id += 1
        self.tab_cart.add_row({'id': self.last_id, 'AnexoThumb': '', 'AnexoUrl': ''}, False)

    def btn_remove_click(self, **event_args):
        self.cart_enable_buttons([])
        selected_indexes = [r.get_index() for r in self.tab_cart.get_selected_rows()]
        self.tab_cart.delete_row(selected_indexes)        
        self.cart_enable_buttons(self.tab_cart.get_selected_data())
        self.cart_save_data([])

    def btn_create_click(self, **event_args):
        self.cart_enable_buttons([])
        selected_data = self.tab_cart.get_selected_data()
        data = self.tab_cart.get_data()
        for r in selected_data:
            i = next(iter([i for i, e in enumerate(data) if e['id'] == r['id']]))
            try:
                resp = anvil.server.call('upsert_produto', r)
                resp['id'] = r['id']
                resp['ValorCusto'] = r['ValorCusto']
                resp['ValorVenda'] = r['ValorVenda']
                data[i] = resp
                self.tab_cart.replace_data(data)
                self.cart_save_data(data)
            except Exception as e:
                routing.alert(e.message, title='Erro ao gravar produto', role='error')
                self.cart_enable_buttons(self.tab_cart.get_selected_data())
                return
        self.cart_enable_buttons(self.tab_cart.get_selected_data())        
                
    def cart_enable_buttons(self, selected_data):
        # enable/disable remove button if there is a selected row
        some_row_is_selected = bool(len(selected_data))
        self.btn_remove.enabled = some_row_is_selected
        # enable/disable create button if there is a selected row and any of it not have a CodigoProduto set
        some_row_has_not_codigo = len([r for r in selected_data if not r.get('CodigoProduto')])
        self.btn_create.enabled = some_row_is_selected and some_row_has_not_codigo

    def cart_save_data(self, data = None):
        print('cart_save_data')
        if not data:
            data = self.tab_cart.get_data()
        def row_to_dict(row):
            print(type(row))
            row = dict(row)
            if 'Anexo' in row:
                row['Anexo'] = [row_to_dict(a) for a in row['Anexo']]
            return row
        produtos = [row_to_dict(r) for r in data]
        print(produtos)
        cart_products_store[self.select_carrinho.selected_value] = produtos

    ### helper functions
    def get_source(self, cell):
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
        self.tab_cart.add_row(data, False, row.getIndex())

    ### search
    def btn_search_click(self, **event_args):
        try:
            dias_cadastro = int(self.inp_dias_cadastro.text.strip())
        except Exception as e:
            print(e)
            dias_cadastro = None
        print(dias_cadastro)
        self.filters = {
            "CodigoDepartamento": self.select_departamento.selected_value,
            "CodigoClassificacao": self.select_classificacao.selected_value,
            "CodigoGrupo": self.select_grupo.selected_value,
            "CodigoModelo": self.select_modelo.selected_value,
            "CodigoMaterial": self.select_material.selected_value,
            "CodigoMarca": self.select_marca.selected_value,
            "RefComplemento": self.inp_ref_complemento.text.strip(),
            "MaxDiasProduto": dias_cadastro,
        }
        produtos = anvil.server.call("get_produtos", 
                                     filters=self.filters,
                                     expand_relations=False, 
                                     expand_produto_estoque=False)
        for p in produtos:
            p['ValorCusto'] = p['ProdutoCompra']['ValorCusto']
            p['ValorVenda'] = p['ProdutoPreco'][0]['ValorVenda']
            p['AnexoUrl'] = p['AnexoPadrao']['Url']
            p['AnexoThumb'] = p['AnexoPadrao']['Thumb']
            del p['ProdutoCompra']
            del p['ProdutoPreco']
            del p['AnexoPadrao']
        self.tab_search.options["placeholder"] = "Nenhum produto encontrado..."
        self.tab_search.replace_data(produtos)

    def btn_send_to_cart_click(self, **event_args):
        items = self.tab_search.get_selected_data()
        for r in items:
            codigo = r['CodigoProduto']
            produto = dict(r)
            print(produto)
            row = self.tab_cart.get_row(codigo)
            if row:
                self.tab_cart.delete_row(codigo)
            self.tab_cart.add_row({'id': codigo, **produto}, False)
            
        Notification(f"{len(items)} produto(s) adicionado(s) com sucesso ao carrinho.",
             title="Produtos adicionados",
             style="success").show()        
        self.tab_search.deselect_row()
    
    def btn_copy_ids_click(self, **event_args):
        self.tab_search.get_selected_data()
        """This method is called when the button is clicked"""
        pass
    
    def select_grupo_change(self, **event_args):
        grupo = self.select_grupo.selected_value
        self.select_modelo.items = self.data.grupo_modelos.get(grupo, [])
        self.select_material.items = self.data.grupo_materiais.get(grupo, [])
        self.select_modelo.enabled = bool(grupo)
        self.select_material.enabled = bool(grupo)

    def cell_editable(self, cell):
        data = cell.getRow().getData()
        return not bool(data.get('CodigoProduto'))
    
    def format_tab_search(self):
        ### tabulator options
        self.tab_search.options.update(tabulator_options)
        self.tab_search.options["placeholder"] = "Nenhum produto para mostrar! Faça uma pesquisa."

        ### column definitions
        col_attrs = {**self.col_attrs}
        lookup_attrs = {**self.lookup_attrs}
        self.tab_search.columns = [
            row_selection_column,
            {"title": "Imagem", "field": "AnexoThumb", "minWidth": 80, "formatter": "image", 
             "formatterParams": {"height":"60px", "width":"80px"}, **col_attrs},
            {"title": "Código", "field": "CodigoProduto", "minWidth": 80, "formatter": self.fmt_link_codigo, **col_attrs},
            {"title": "Departamento", "field": "CodigoDepartamento", "minWidth": 120, **lookup_attrs},
            {"title": "Classificação", "field": "CodigoClassificacao", "minWidth": 120, **lookup_attrs},
            {"title": "Grupo", "field": "CodigoGrupo", "minWidth": 120, **lookup_attrs},
            {"title": "Modelo", "field": "CodigoModelo", "minWidth": 120, **lookup_attrs},
            {"title": "Material", "field": "CodigoMaterial", "minWidth": 120, **lookup_attrs},
            {"title": "Marca", "field": "CodigoMarca", "minWidth": 150, **lookup_attrs},
            {"title": "Ref.fabricante", "field": "ReferenciaFabricante", "minWidth": 120, "editor": True, **col_attrs},
            {"title": "Complemento", "field": "Complemento", "minWidth": 120, "editor": True, **col_attrs}
        ]

        ### table events
        # self.tab_search.on("row_selection_changed", lambda data, rows: self.cart_enable_buttons(data))
        self.tab_search.on("table_built", lambda: self.tab_search.setLocale("pt-br"))

        def data_loading(data):
            print(f"data_loading: {len(data) if data else 0}")
        self.tab_search.on('dataLoading', data_loading)
    
    def format_tab_cart(self):
        ### tabulator options
        self.tab_cart.options.update(tabulator_options)
        self.tab_cart.options["placeholder"] = "Nenhum produto neste carrinho!"
        
        ### column definitions
        col_attrs = {**self.col_attrs}
        lookup_attrs = {**self.lookup_attrs}
        self.tab_cart.columns = [
            row_selection_column,
            {"title": "Imagem", "field": "AnexoThumb", "minWidth": 80, "formatter": "image", 
             "formatterParams": {"height":"60px", "width":"80px"}, **col_attrs},
            {"title": "Código", "field": "CodigoProduto", "minWidth": 80, "formatter": self.fmt_link_codigo, **col_attrs},
            {"title": "Departamento", "field": "CodigoDepartamento", "minWidth": 120, **lookup_attrs},
            {"title": "Classificação", "field": "CodigoClassificacao", "minWidth": 120, **lookup_attrs},
            {"title": "Grupo", "field": "CodigoGrupo", "minWidth": 120, **lookup_attrs},
            {"title": "Modelo", "field": "CodigoModelo", "minWidth": 120, **lookup_attrs},
            {"title": "Material", "field": "CodigoMaterial", "minWidth": 120, **lookup_attrs},
            {"title": "Marca", "field": "CodigoMarca", "minWidth": 150, **lookup_attrs},
            {"title": "Ref.fabricante", "field": "ReferenciaFabricante", "minWidth": 120, "editor": True, **col_attrs},
            {"title": "Complemento", "field": "Complemento", "minWidth": 120, "editor": True, **col_attrs},
            {"title": "Custo", "field": "ValorCusto", "minWidth": 80, "editor": "number", **col_attrs},
            {"title": "Preço", "field": "ValorVenda", "minWidth": 80, "editor": "number", **col_attrs},
            {"title": "Grupo tamanho", "field": "CodigoProdutoTamanhoGrupo", "minWidth": 150, **lookup_attrs},
            {"title": "Grupo cor", "field": "CodigoProdutoCorGrupo", "minWidth": 120, **lookup_attrs},
            {"title": "Anotação", "field": "Anotacao", "minWidth": 200, "editor": "textarea", "editorParams": {"verticalNavigation": "editor"}, **col_attrs},
            {'formatter': lambda cell: consts.clone_icon, 'cell_click': self.clone_click, "frozen": "right", **self.btn_attrs},
        ]

        ### table events
        self.tab_cart.on("row_selection_changed", lambda data, rows: self.cart_enable_buttons(data))
        self.tab_cart.on("table_built", lambda: self.tab_cart.setLocale("pt-br"))
        self.tab_cart.on("data_changed", lambda data: self.cart_save_data(data))

        def cell_edited(cell):
            # clear modelo and material when changing grupo
            if cell.get_field() == "CodigoGrupo":
                cell.get_row().update({"CodigoModelo": None, "CodigoMaterial": None})            
        self.tab_cart.on("cell_edited", cell_edited)

