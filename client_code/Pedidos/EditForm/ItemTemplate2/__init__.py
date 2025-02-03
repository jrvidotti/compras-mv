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
from ....Produtos.data import (
    get_tamanhos_produto,
    get_cores_produto,
    get_cores_nome,
    get_tamanhos_nome,
)
from ...data import get_pedido_grades, get_grade_empresa, get_letra_grade


class ItemTemplate2(ItemTemplate2Template):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)
        self.cores = get_cores_produto(self.item["Produto"]["ProdutoEstoque"])
        self.tamanhos = get_tamanhos_produto(self.item["Produto"]["ProdutoEstoque"])

    def form_show(self, **event_args):
        self.columns_grade = [
            {
                "title": f"{self.item['Produto']['CodigoProduto']} - {self.item['Produto']['NomeProduto']}",
                "data_key": "cor",
            }
        ]
        for empresa in self.parent.empresas:
            self.columns_grade += [
                {
                    "title": empresa,
                    "data_key": f"qtd_{empresa}",
                    "width": 50,
                    "align": "center",
                    "on_click": self.done_change,
                }
            ]
        self.columns_grade += [
            {"title": "Grade", "data_key": "tot_grade", "width": 100}
        ]
        # self.columns_grade += [{'width': 30, 'on_click': self.row_delete, 'icon': 'fa:times'}]

        self.items_grade = []
        for c in self.cores:
            row = {"cor": c["NomeProdutoCor"]}
            for e in self.parent.empresas:
                grade_empresa = get_grade_empresa(self.item, c["CodigoProdutoCor"], e)
                print(grade_empresa)
                letra = get_letra_grade(self.parent.grades, grade_empresa)
                print(letra)
            self.items_grade += [row]
        print(self.items_grade)
        self.grid_grades.settings = {
            "rows_per_page": 0,
            "show_page_controls": False,
            "last_row_has_summary": False,
            # 'on_click': self.row_click,
        }

        self.grid_grades.columns = self.columns_grade
        self.grid_grades.items = self.items_grade

    def row_delete(self, sender, item, column, **event_args):
        alert(
            f"You clicked on DELETE\n\nitem: {item}\n\ncolumn: {column}\n\nsender: {sender}\n\nevent_args: {event_args}",
            large=True,
        )

    def done_change(self, sender, item, column, **event_args):
        alert(
            f"You clicked on the CHECKBOX\n\nitem: {item}\n\ncolumn: {column}\n\nsender: {sender}\n\nevent_args: {event_args}",
            large=True,
        )

    def row_click(self, sender, item, **event_args):
        alert(
            f"You clicked on the ROW\n\nitem: {item}\n\nsender: {sender}\n\nevent_args: {event_args}",
            large=True,
        )
