import json
import os
from pprint import pprint
import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import io
import openpyxl
import pandas as pd

from .utils.pedido.import_distribuicao import get_pedido_payload_from_distribuicao_obs


# @anvil.server.callable
# def export_to_excel(data, columns):
#     df = pd.DataFrame(data, columns=columns)
#     content = io.BytesIO()
#     df.to_excel(content, index=False)
#     content.seek(0, 0)
#     return BlobMedia(content=content.read(), content_type="application/vnd.ms-excel")


@anvil.server.callable
def get_user_prefs():
    user = anvil.users.get_user()
    return app_tables.userprefs.client_writable(User=user)


@anvil.server.callable
def open_test_sheet():
    # print(os.listdir(os.curdir))
    # print("2023-08 GRENDENE 21807.xlsx")
    filename = "2023-08 GRENDENE 21807.xlsx"
    workbook = openpyxl.load_workbook(filename, data_only=True)
    pedido = get_pedido_payload_from_distribuicao_obs(workbook)
    if not len(pedido["PedidoProduto"]):
        raise Exception("Não há itens a serem importados")

    extra_info = [
        {
            "CodigoPedido": pp["CodigoPedido"],
            "CodigoPedidoProduto": i + 1,
            "CodigoProduto": pp["CodigoProduto"],
            "ObsProduto": pp["ObsProduto"],
        }
        for i, pp in enumerate(pedido["PedidoProduto"])
    ]
    print(json.dumps(extra_info, indent=4))
    codigo_pedido = pedido["PedidoProduto"][0]["CodigoPedido"]
    # pedido_atual = backup_pedido_produtos(codigo_pedido)
    # remove_pedido_produtos(pedido_atual)
    # insert_pedido_produtos(pedido)
    print(codigo_pedido)
    return codigo_pedido
