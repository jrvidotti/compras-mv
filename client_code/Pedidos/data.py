import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from itertools import chain, groupby

def sum_qtde_cores_empresas(pedido_produto_estoque, codigo_cor):
    key_func = lambda k: k["CodigoEmpresa"]

    filtered_list = [
        ppe["PedidoProdutoEstoqueEmpresa"]
        for ppe in pedido_produto_estoque
        if ppe["ProdutoEstoque"]["CodigoProdutoCor"] == codigo_cor
    ]
    
    list_qtde = sorted(chain(*filtered_list), key=key_func)
    
    sum_qtde = {}
    for key, value in groupby(list_qtde, key_func):
        sum_qtde[key] = sum(v["Quantidade"] for v in value)

    return sum_qtde