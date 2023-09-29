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
    def load_data(self):
        self.data = get_items_produtos_atributos()
        self.data.grupo_modelos = get_grupo_modelos()
        self.data.grupo_materiais = get_grupo_materiais()
        
        self.tabulator.data = [{
            'CodigoProduto': 123456,
            'CodigoDepartamento': 48,
            'CodigoClassificacao': 23,
            'CodigoGrupo': 1,
            'CodigoModelo': 52,
            'CodigoMaterial': None,
            'CodigoMarca': 296,
            'ReferenciaFabricante': '12301',
        }, {
            'CodigoDepartamento': 47,
            'CodigoClassificacao': 23,
            'CodigoGrupo': 128,
            'CodigoModelo': 707,
            'CodigoMaterial': None,
            'CodigoMarca': 1161,
            'ReferenciaFabricante': '12302',            
        }, {
            'CodigoDepartamento': 56,
            'CodigoClassificacao': 34,
            'CodigoGrupo': 130,
            'CodigoModelo': 324,
            'CodigoMaterial': 5,
            'CodigoMarca': 1010,
            'ReferenciaFabricante': '12303',
        }]
    
    def __init__(self, **properties):
        self.init_components(**properties)
        # busca atributos dos produtos (self.data) e produtos (self.tabulator.data)
        self.load_data()
        format_tabulator(self.tabulator, self.data)
        
    def form_show(self, **event_args):
        """This method is called when the column panel is shown on the screen"""
        pass


def list_tuple_to_dict(lst):
    return [{'label': t[0], 'value': t[1]} for t in lst]

def format_tabulator(tabulator, data):
    def get_source(cell):
        field = cell.get_field()
        if field in ['CodigoModelo', 'CodigoMaterial']:
            row = cell.get_data()
            grupo = row['CodigoGrupo']
            
        if field == 'CodigoDepartamento':
            src = data.departamentos
        elif field == 'CodigoClassificacao':
            src = data.classificacoes
        elif field == 'CodigoGrupo':
            src = data.grupos
        elif field == 'CodigoMarca':
            src = data.marcas
        elif field == 'CodigoProdutoTamanhoGrupo':
            src = data.tamanho_grupos
        elif field == 'CodigoProdutoCorGrupo':
            src = data.cor_grupos
        elif field == 'CodigoModelo':
            src = data.grupo_modelos[grupo]
        elif field == 'CodigoMaterial':
            src = data.grupo_materiais[grupo]
        else:
            raise Exception(f'Lista para campo {field} não encontrada')
            
        return src
    
    def formatter(cell, **params):
        src = get_source(cell)
        value = cell.get_value()
        filtered = [item for item in src if item[1] == value]
        return filtered[0][0] if len(filtered) else None

    def fmt_link_codigo(cell, **params):
        value = cell.get_value()
        return f"""
            <a target='_blank' href='https://modaverao.tagone.com.br/#/produto/{value}'>
                <span style='color:#3FB449; font-weight:bold;'>
                    {value}
                </span>
            </a>""" if value else None
    
    def values_lookup(cell, *params):
        src = get_source(cell)
        return list_tuple_to_dict(src)

    def sel_click(e, cell):
        row = cell.get_row()
        sel = bool(cell.get_value())
        row.update({"sel": not sel})
        
    lookup_editor_params = {
        "valuesLookup": values_lookup, 
        "sort": "asc", 
        "autocomplete": True, 
        "allowEmpty": False, 
        "listOnEmpty": True, 
        "placeholderEmpty": "Nenhum item encontrado",
    }
    tabulator.options["layout"] = "fitDataFill"
    tabulator.options["row_height"] = 40
    tabulator.columns = [
        {"title": "X", "field": "sel", "hozAlign":"center", "formatter":"tickCross", "cellClick": sel_click, 'frozen': True, "vertAlign": "middle"},
        {"title": "Código", "field": "CodigoProduto", "minWidth": 80, "formatter": fmt_link_codigo, "vertAlign": "middle"},
        {"title": "Departamento", "field": "CodigoDepartamento", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Classificação", "field": "CodigoClassificacao", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Grupo", "field": "CodigoGrupo", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Modelo", "field": "CodigoModelo", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Material", "field": "CodigoMaterial", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Marca", "field": "CodigoMarca", "minWidth": 150, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Ref.fabricante", "field": "ReferenciaFabricante", "minWidth": 120, "editor": True, "vertAlign": "middle"},
        {"title": "Complemento", "field": "Complemento", "minWidth": 120, "editor": True, "vertAlign": "middle"},
        {"title": "Custo", "field": "ValorCusto", "minWidth": 80, "editor": "number", "vertAlign": "middle"},
        {"title": "Preço", "field": "ValorVenda", "minWidth": 80, "editor": "number", "vertAlign": "middle"},
        {"title": "Grupo tamanho", "field": "CodigoProdutoTamanhoGrupo", "minWidth": 150, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Grupo cor", "field": "CodigoProdutoCorGrupo", "minWidth": 120, "editor": "list", "formatter": formatter, "editorParams": lookup_editor_params, "vertAlign": "middle"},
        {"title": "Anotação", "field": "Anotacao", "minWidth": 200, "editor": "textarea", "editorParams": {"verticalNavigation": "editor"}, "vertAlign": "middle"},
    ]

    def save_changes(data):
        print('save')
        print([dict(row) for row in data])
        
    tabulator.on("dataChanged", save_changes)

    def freeze_row(*args, **kwargs):
        print(args)
        print(kwargs)
        rows = tabulator.getRows()
        if len(rows):
            rows[0].freeze()
            
    tabulator.on("dataProcessed", freeze_row)

    def function(row){
        //create and style holder elements
       var holderEl = document.createElement("div");
       var tableEl = document.createElement("div");

       holderEl.style.boxSizing = "border-box";
       holderEl.style.padding = "10px 30px 10px 10px";
       holderEl.style.borderTop = "1px solid #333";
       holderEl.style.borderBotom = "1px solid #333";
       

       tableEl.style.border = "1px solid #333";

       holderEl.appendChild(tableEl);

       row.getElement().appendChild(holderEl);

       var subTable = new Tabulator(tableEl, {
           layout:"fitColumns",
           data:row.getData().serviceHistory,
           columns:[
           {title:"Date", field:"date", sorter:"date"},
           {title:"Engineer", field:"engineer"},
           {title:"Action", field:"actions"},
           ]
       })
    },