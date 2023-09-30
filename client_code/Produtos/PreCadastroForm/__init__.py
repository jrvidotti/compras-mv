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
from anvil_extras.storage import local_storage

from ...Globals import consts
from ..data import get_items_produtos_atributos, get_grupo_modelos, get_grupo_materiais

def list_tuple_to_dict(lst):
    return [{'label': t[0], 'value': t[1]} for t in lst]


@routing.route(consts.produto_pre, title=f"Pré-cadastro de {consts.produto_plural} | {consts.app_name}", full_width_row=True)
class PreCadastroForm(PreCadastroFormTemplate):    
    def __init__(self, **properties):
        self.last_id = 0
        self.init_components(**properties)
        self.load_data()
        self.format_tabulator()
        
    def load_data(self):
        print('load data')
        self.data = get_items_produtos_atributos()
        self.data.grupo_modelos = get_grupo_modelos()
        self.data.grupo_materiais = get_grupo_materiais()

    def load_produtos(self):
        print('load produtos')
        produtos = local_storage.get(consts.key_produtos_cadastro, [])
        self.last_id = max([p.get('id') or 0 for p in produtos] + [0]) or 0
        self.tabulator.replace_data(produtos)
    
    def form_show(self, **event_args):
        self.tabulator.on("tableBuilt", self.load_produtos)

    def btn_add_click(self, **event_args):
        self.last_id += 1
        self.tabulator.add_row({'id': self.last_id}, False)

    def format_tabulator(self):
        def get_source(cell):
            field = cell.get_field()
            if field in ['CodigoModelo', 'CodigoMaterial']:
                row = cell.get_data()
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

        def row_fmt(row):
            data = row.get_data()
            row.get_element().style.backgroundColor = "white" if not data['sel'] else 'PaleGreen'
        
        def cell_fmt(cell):
            src = get_source(cell)
            value = cell.get_value()
            filtered = [item for item in src if item[1] == value]
            return filtered[0][0] if len(filtered) else None
    
        def fmt_link_codigo(cell):
            value = cell.get_value()
            return f"""
                <a target='_blank' href='https://modaverao.tagone.com.br/#/produto/{value}'>
                    <span style='color:#3FB449; font-weight:bold;'>
                        {value}
                    </span>
                </a>""" if value else None
        
        def values_lookup(cell, _):
            src = get_source(cell)
            return list_tuple_to_dict(src)
    
        def sel_click(e, cell):
            row = cell.get_row()
            sel = bool(cell.get_value())
            row.update({"sel": not sel})
    
        def clone_click(e, cell):
            row = cell.get_row()
            data = dict(row.get_data())
            del data['ReferenciaFabricante']
            self.last_id += 1
            data['id'] = self.last_id
            self.tabulator.add_row(data, False, row.getIndex())

        def delete_click(e, cell):
            row = cell.get_row()
            row.delete()

        def on_table_built():
            self.tabulator.setLocale("pt-br")

        def on_data_changed(data):
            produtos = [dict(row) for row in data]
            local_storage[consts.key_produtos_cadastro] = produtos

        def on_cell_edited(cell):
            if cell.get_field() == "CodigoGrupo":
                cell.get_row().update({"CodigoModelo": None, "CodigoMaterial": None})
            
        self.tabulator.options['rowFormatter'] = row_fmt
        self.tabulator.options["layout"] = "fitDataFill"
        self.tabulator.options["row_height"] = 40
        self.tabulator.options["langs"] = {
            "pt-br": {
                "pagination": {
                    "first": "Primeira",
                    "first_title": "Primeira página",
                    "last": "Última",
                    "last_title": "Última página",
                    "prev": "Anterior",
                    "prev_title": "Página anterior",
                    "next": "Próxima",
                    "next_title": "Próxima página",
                    "all": "Todas",
                },
            }
        }
    
        lookup_editor_params = {
            "valuesLookup": values_lookup, 
            "sort": "asc", 
            "autocomplete": True, 
            "allowEmpty": False, 
            "listOnEmpty": True, 
            "clearable": True,
            "placeholderEmpty": "Nenhum item encontrado",
        }   
        
        self.tabulator.columns = [
            {"title": "Sel", "field": "sel", "hozAlign":"center", "formatter": "tickCross", "cellClick": sel_click, 'frozen': "left", "vertAlign": "middle", "headerSort": False},
            {"title": "Código", "field": "CodigoProduto", "minWidth": 80, "formatter": fmt_link_codigo, "vertAlign": "middle"},
            {"title": "Departamento", "field": "CodigoDepartamento", "minWidth": 120, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Classificação", "field": "CodigoClassificacao", "minWidth": 120, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Grupo", "field": "CodigoGrupo", "minWidth": 120, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Modelo", "field": "CodigoModelo", "minWidth": 120, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Material", "field": "CodigoMaterial", "minWidth": 120, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Marca", "field": "CodigoMarca", "minWidth": 150, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Ref.fabricante", "field": "ReferenciaFabricante", "minWidth": 120, "editor": True, "vertAlign": "middle"},
            {"title": "Complemento", "field": "Complemento", "minWidth": 120, "editor": True, "vertAlign": "middle"},
            {"title": "Custo", "field": "ValorCusto", "minWidth": 80, "editor": "number", "vertAlign": "middle"},
            {"title": "Preço", "field": "ValorVenda", "minWidth": 80, "editor": "number", "vertAlign": "middle"},
            {"title": "Grupo tamanho", "field": "CodigoProdutoTamanhoGrupo", "minWidth": 150, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Grupo cor", "field": "CodigoProdutoCorGrupo", "minWidth": 120, "editor": "list", "formatter": cell_fmt, "editorParams": lookup_editor_params, "vertAlign": "middle"},
            {"title": "Anotação", "field": "Anotacao", "minWidth": 200, "editor": "textarea", "editorParams": {"verticalNavigation": "editor"}, "vertAlign": "middle"},
            {"title": "", "hozAlign":"center", "formatter": lambda cell: "<i class='fa fa-clone'></i>", "cellClick": clone_click, "frozen": "right", "vertAlign": "middle", "headerSort": False},
            {"title": "", "hozAlign":"center", "formatter": lambda cell: "<i class='fa fa-trash'></i>", "cellClick": delete_click, "frozen": "right", "vertAlign": "middle", "headerSort": False},
        ]

        self.tabulator.on("dataChanged", on_data_changed)
        self.tabulator.on("tableBuilt", on_table_built)
        self.tabulator.on("cellEdited", on_cell_edited)