from ._anvil_designer import PreCadastroFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import routing

from ...Globals import consts

@routing.route(consts.produto_pre, title=f"Pré-cadastro de {consts.produto_plural} | {consts.app_name}")
class PreCadastroForm(PreCadastroFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        self.tabulator.data = [{
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 'CALCA',
            'modelo': 'SLIM',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12301',
        }, {
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 'BERMUDA',
            'modelo': 'JOGGER',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12302',            
        }, {
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 'CALCA',
            'modelo': 'SKINNY',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12303',
        }]

        # //label - the text lable for the item
        # //value - the value for the item
        # //item - the original value object for the item
        # //element - the DOM element for the item
        def item_formatter(label, value, item, element): 
            print(f'{label}, {value}, {item}, {element}')
            return label
        grupos = [
            {'value': 3, 'label': "CAMISETA", 'modelos': [
                {'value': 1, 'label': "CARECA"},
                {'value': 2, 'label': "GOLA V"},
            ]},
            {'value': 1, 'label': "BERMUDA", 'modelos': [
                {'value': 1, 'label': "JOGGER"},
            ]},
            {'value': 2, 'label': "CALCA", 'modelos': [
                {'value': 1, 'label': "SLIM"},
                {'value': 2, 'label': "SKINNY"},
            ]},
        ]
        def values_lookup_fn(cell, filter_item):
            print(cell.get_field())
            print(cell.get_value())
            print(filter_item)
            return ["AAA", "BBB"]
        self.tabulator.columns = [
    	 	{"title": "Grupo", "field": "grupo", "editor": "list", "editorParams": {
                "values": [g["label"] for g in grupos],
                "sort": "asc", 
                "autocomplete": True, 
                "allowEmpty": False, 
                "listOnEmpty": True, 
                "freetext": True,
            }},
    	 	{"title": "Modelo", "field": "modelo", "editor": "list", "editorParams": {
                "valuesLookup": values_lookup_fn,
                "sort": "asc", 
                "autocomplete": True, 
                "allowEmpty": False, 
                "listOnEmpty": True, 
                "freetext": True,
            }},            
    	 	{"title":"Age", "field":"age", "hoz_align":"left", "formatter":"progress", "editor": True},            
    	 	{"title":"Date Of Birth", "field":"dob", "sorter":"date", "hoz_align":"center", "editor": True},
        ]

    def form_show(self, **event_args):
        """This method is called when the column panel is shown on the screen"""
        pass

    def tabulator_cell_edited(self, cell, **event_args):
        print(cell.get_value())
        print(cell.get_data())

        self.tabulator.columns
        
        if cell.get_field() == 'grupo':
            print(cell.getValue())
            print(cell.getData())

        