from ._anvil_designer import ItemTemplate2Template
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from ....Produtos.data import get_tamanhos_produto, get_cores_produto

class ItemTemplate2(ItemTemplate2Template):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)
        print(self.item)
        cores = get_cores_produto(self.item['Produto']['ProdutoEstoque'])
        print(cores)
        tamanhos = get_tamanhos_produto(self.item['Produto']['ProdutoEstoque'])
        print(tamanhos)
        grid = DataGrid()
        self.add_component(grid)
        columns = [{"id": "cor", "title": "Cor", "data_key": "cor"}]
        for t in tamanhos:
            columns += [{"id": t, "title": t, "data_key": t}]
        columns += [{"id": "tot_grade", "title": "Qt.grade", "data_key": "tot_grade"}]
        grid.columns = columns
        grid.show_page_controls = False
        rp = RepeatingPanel(item_template=DataRowPanel)
        rp.spacing_above = "none"
        rp.spacing_below = 'none'
        # rp.items = [{""} for c in cores]
        grid.add_component(rp) 
