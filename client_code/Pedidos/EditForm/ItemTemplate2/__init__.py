from ._anvil_designer import ItemTemplate2Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from DataGridJson import DataGridJson
from ....Produtos.data import get_tamanhos_produto, get_cores_produto, get_cores_nome, get_tamanhos_nome

class ItemTemplate2(ItemTemplate2Template):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)
        print(self.item)
        cores = get_cores_produto(self.item['Produto']['ProdutoEstoque'])
        tamanhos = get_tamanhos_produto(self.item['Produto']['ProdutoEstoque'])
        # columns = [{"id": "cor", "title": "Cor", "data_key": "cor"}]
        # for t in tamanhos:
        #     columns += [{"id": str(t["CodigoProdutoTamanho"]), 
        #                  "title": t["NomeProdutoTamanho"], 
        #                  "data_key": str(t["CodigoProdutoTamanho"])}]
        # columns += [{"id": "tot_grade", "title": "Qt.grade", "data_key": "tot_grade"}]
        
    def form_show(self, **event_args):
        self.columns_grade = [
            {'title': 'Container', 'data_key': 'container', 'width': 110, 'header_sort_on_click': True},
            {'title': 'Content',   'data_key': 'content',                 'header_sort_on_click': True},
            {'title': 'Done',      'data_key': 'done',      'width':  80, 'header_sort_on_click': True, 'align': 'center', 'checkbox': True, 'on_change': self.done_change},
            {'title': 'Quantity',  'data_key': 'qty',       'width':  95, 'header_sort_on_click': True, 'align': 'center'},
            {'title': 'Weight',    'data_key': 'weight',    'width':  90, 'header_sort_on_click': True, 'align': 'center'},
            {'width': 100, 'on_click': self.row_delete, 'icon': 'fa:times', 'text': 'Delete'},
        ]

        self.items_grade = [
            {'container': 'Box 1', 'content': 'Candies',           'done': True,  'qty': 3,        'weight': 10},
            {'container': 'Box 1', 'content': 'Cookies',           'done': True,  'qty': 2,        'weight': 10},
            {'container': 'Bag',   'content': 'Little cakes',      'done': False, 'qty': 7,        'weight': 15},
            {'container': 'Bag',   'content': 'Big cakes',         'done': False, 'qty': 1,        'weight': 10},
            {'container': 'Bag',   'content': 'Medium size cakes', 'done': False, 'qty': 2,        'weight': 5},
            {'container': 'Box 2', 'content': 'Cupcakes',          'done': True,  'qty': 20,       'weight': 30},
            {                                                                     'qty': 'Total:', 'weight': 20+25+30},
        ]

        self.grid_grades.settings = {
            'rows_per_page': 0,
            'show_page_controls': False,
            'last_row_has_summary': True,
        }

        self.grid_grades.columns = self.columns_grade
        self.grid_grades.items = self.items_grade

    def row_delete(self, sender, item, column, **event_args):
        alert(f'You clicked on DELETE\n\nitem: {item}\n\ncolumn: {column}\n\nsender: {sender}\n\nevent_args: {event_args}', large=True)

    def done_change(self, sender, item, column, **event_args):
        alert(f'You clicked on the CHECKBOX\n\nitem: {item}\n\ncolumn: {column}\n\nsender: {sender}\n\nevent_args: {event_args}', large=True)

