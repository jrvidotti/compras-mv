from collections import defaultdict
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import xlsxwriter
import io
from ..utils.pedido.export_distribuicao import pedido_distribuicao_to_workbook
from ..utils.pedido.import_distribuicao import get_pedido_payload_from_distribuicao, get_pedido_payload_from_distribuicao_obs
import openpyxl
from datetime import datetime


@anvil.server.callable
def import_pedido_distribuicao(arquivo):
    content = io.BytesIO(arquivo.get_bytes())
    workbook = openpyxl.load_workbook(content, data_only=True)
    pedido = get_pedido_payload_from_distribuicao(workbook)
    if not len(pedido['PedidoProduto']):
        raise Exception("Não há itens a serem importados")
    codigo_pedido = pedido['PedidoProduto'][0]['CodigoPedido']
    pedido_atual = backup_pedido_produtos(codigo_pedido)
    remove_pedido_produtos(pedido_atual)
    insert_pedido_produtos(pedido)
    return codigo_pedido

@anvil.server.callable
def import_pedido_distribuicao_obs(arquivo):
    content = io.BytesIO(arquivo.get_bytes())
    workbook = openpyxl.load_workbook(content, data_only=True)
    pedido = get_pedido_payload_from_distribuicao_obs(workbook)
    if not len(pedido['PedidoProduto']):
        raise Exception("Não há itens a serem importados")
    codigo_pedido = pedido['PedidoProduto'][0]['CodigoPedido']  
    extra_info = []
    for i, pp in enumerate(pedido["PedidoProduto"]):
        extra_info.append({
            "CodigoPedidoProduto": i + 1,
            "CodigoProduto": pp["CodigoProduto"],
            "ObsProduto": pp["ObsProduto"],
        })
        del pp["ObsProduto"]
    
    pedido_atual = backup_pedido_produtos(codigo_pedido)
    remove_pedido_produtos(pedido_atual)
    insert_pedido_produtos(pedido)

    info = app_tables.pedido_info.get(codigo_pedido=codigo_pedido)
    if info:
        info.delete()
    app_tables.pedido_info.add_row(codigo_pedido=codigo_pedido, extra_info=extra_info)
    
    return codigo_pedido
    
def backup_pedido_produtos(codigo_pedido):
    pedido_produtos = get_pedido_by_codigo(codigo_pedido)    
    app_tables.backup_pedido.add_row(codigo_pedido=codigo_pedido, data_hora=datetime.now(),dados=pedido_produtos)
    return pedido_produtos

def remove_pedido_produtos(pedido):
    if len(pedido['PedidoProduto']):
        payload = {
            "CodigoPedido": pedido['PedidoProduto'][0]['CodigoPedido'],
            "CodigoPedidoProduto": [p['CodigoPedidoProduto'] for p in pedido['PedidoProduto']]
        }
        resp = anvil.server.call('tagone_post', '/PedidoProduto/Deletar', payload)
        print(resp)
    else:
        print('Náo há itens a deletar')

def insert_pedido_produtos(pedido):
    resp = anvil.server.call('tagone_post', '/PedidoProduto/Gravar', pedido)
    print(resp)

def get_pedido_by_codigo(codigo_pedido):
    """busca pedido no formato correto para fazer um backup dos itens atuais do pedido"""
    codigo_pedido = int(codigo_pedido)
    url = f"""/Pedido
        ?$filter=CodigoPedido eq {codigo_pedido}
        &$select=PedidoProduto
        &$expand=PedidoProduto($select=CodigoPedido,CodigoPedidoProduto,CodigoProduto,ValorProduto,ValorVenda,PedidoProdutoEstoque
            ;$expand=PedidoProdutoEstoque($select=CodigoProdutoEstoque
                ;$expand=PedidoProdutoEstoqueEmpresa($select=CodigoEmpresa,Quantidade)
                ,ProdutoEstoque($select=CodigoProdutoEstoque,CodigoProduto)))"""
    url = url.replace("    ", "").replace("\n", "")
    pedidos = anvil.server.call("tagone_get", url=url)
    if len(pedidos) == 0:
        raise Exception(f"Pedido {codigo_pedido} não encontrado")
    return pedidos[0]
