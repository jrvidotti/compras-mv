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
from ..data import get_items_produtos_atributos, get_grupo_modelos, get_grupo_materiais

@routing.route(consts.produto_pre, title=f"Pré-cadastro de {consts.produto_plural} | {consts.app_name}", full_width_row=True)
class PreCadastroForm(PreCadastroFormTemplate):
    def list_tuple_to_dict(self, lst):
        return [{'label': t[0], 'value': t[1]} for t in lst]
    
    def load_data(self):
        self.prod_atributos = get_items_produtos_atributos()
        self.grupo_modelos = get_grupo_modelos()
        self.grupo_materiais = get_grupo_materiais()
        return
    
    def __init__(self, **properties):
        self.init_components(**properties)
        self.load_data()
    
        self.tabulator.data = [{
            'departamento': 48,
            'classificacao': 23,
            'grupo': 1,
            'modelo': 52,
            'material': None,
            'marca': 296,
            'ref_fabricante': '12301',
        }, {
            'departamento': 47,
            'classificacao': 23,
            'grupo': 128,
            'modelo': 707,
            'material': None,
            'marca': 1161,
            'ref_fabricante': '12302',            
        }, {
            'departamento': 56,
            'classificacao': 34,
            'grupo': 130,
            'modelo': 324,
            'material': 5,
            'marca': 1010,
            'ref_fabricante': '12303',
        }]

        def get_source(cell):
            field = cell.get_field()
            if field in ['modelo', 'material']:
                row = cell.get_data()
                grupo = row['grupo']
                
            if field == 'departamento':
                src = self.prod_atributos['departamentos']
            elif field == 'classificacao':
                src = self.prod_atributos['classificacoes']
            elif field == 'grupo':
                src = self.prod_atributos['grupos']
            elif field == 'marca':
                src = self.prod_atributos['marcas']
            elif field == 'tamanho_grupo':
                src = self.prod_atributos['tamanho_grupos']
            elif field == 'cor_grupo':
                src = self.prod_atributos['cor_grupos']
            elif field == 'modelo':
                src = self.grupo_modelos[grupo]
            elif field == 'material':
                src = self.grupo_materiais[grupo]
            else:
                raise Exception(f'Lista {field} não encontrada')
                
            return src
        
        def formatter(cell, **params):
            src = get_source(cell)
            value = cell.get_value()
            filtered = [item for item in src if item[1] == value]
            return filtered[0][0] if len(filtered) else None
        
        def values_lookup(cell, *params):
            src = get_source(cell)
            return self.list_tuple_to_dict(src)
                
        lookup_editor_params = {
            "valuesLookup": values_lookup, 
            "sort": "asc", 
            "autocomplete": True, 
            "allowEmpty": False, 
            "listOnEmpty": True, 
            # "freetext": True,
            "placeholderEmpty": "Nenhum item encontrado",
        }
        self.tabulator.layout = "fitDataFill"
        print_icon = lambda cell: "<i class='fa fa-print'></i>"
        print_click = lambda e, cell: alert("Printing row data for: " + cell.getRow().getData()['ref_fabricante'])
        self.tabulator.columns = [
            {"formatter":"rownum", "hozAlign":"center", "width":40},
            {"title":"X", "field":"sel", "editor":"tickCross", "hozAlign":"center", "formatter":"tickCross"},
            {"formatter": print_icon, "width":40, "hozAlign":"center", "cellClick": print_click},
            {"formatter":"buttonCross", "width":30, "hozAlign":"center"},
    	 	{"title": "Departamento", "field": "departamento", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Classificação", "field": "classificacao", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Grupo", "field": "grupo", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Modelo", "field": "modelo", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Material", "field": "material", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Marca", "field": "marca", "minWidth": 150, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Ref.fabricante", "field": "ref_fabricante", "minWidth": 120, "editor": True},
    	 	{"title": "Complemento", "field": "complemento", "minWidth": 120, "editor": True},
    	 	{"title": "Custo", "field": "vlr_custo", "minWidth": 80, "editor": "number"},
    	 	{"title": "Preço", "field": "vlr_venda", "minWidth": 80, "editor": "number"},
    	 	{"title": "Grupo tamanho", "field": "tamanho_grupo", "minWidth": 150, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Grupo cor", "field": "cor_grupo", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params},
    	 	{"title": "Anotação", "field": "anotacao", "minWidth": 200, "editor": "textarea", "editorParams": {
                "verticalNavigation": "editor",
            }},
        ]

    def form_show(self, **event_args):
        """This method is called when the column panel is shown on the screen"""
        pass

    # def tabulator_cell_edited(self, cell, **event_args):
    #     print(cell.get_value())
    #     print(cell.get_data())
    #     if cell.get_field() == 'grupo':
    #         if cell.get_value() != cell.get_old_value():
    #             print('update')
    #             row = cell.get_row()
    #             row.update({"modelo": None})
        