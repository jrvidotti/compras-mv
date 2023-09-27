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
            'grupo': 2,
            'modelo': 'SLIM',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12301',
        }, {
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 1,
            'modelo': 'JOGGER',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12302',            
        }, {
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 2,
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
        def formatter(cell, **params):
            value = cell.get_value()
            if cell.get_field() == 'grupo':
                try:
                    grupo = [g for g in grupos if g['value'] == value][0]
                    return grupo['label']
                except:
                    print(f'grupo não existe: {value}')
            return value
        def values_lookup_fn(cell, _):
            if cell.get_field() == 'modelo':
                row = cell.get_data()
                try:
                    grupo = [g for g in grupos if g['label'] == row['grupo']][0]
                except:
                    print(f'Erro: grupo nao encontrado')
                    print(row)
                    return []
                return [m['label'] for m in grupo['modelos']]
        self.tabulator.columns = [
    	 	{"title": "Grupo", "field": "grupo", "editor": "list", "formatter": formatter, "editorParams": {
                "values": grupos,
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
        if cell.get_field() == 'grupo':
            if cell.get_value() != cell.get_old_value():
                print('update')
                row = cell.get_row()
                row.update({"modelo": None})
        