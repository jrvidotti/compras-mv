from collections import defaultdict
import anvil.server
import xlsxwriter
import io
from ..utils.pedido.export_distribuicao import pedido_distribuicao_to_workbook
from ..utils.pedido.import_distribuicao import get_pedido_payload_from_distribuicao


@anvil.server.callable
def import_pedido_distribuicao(arquivo):
    print(arquivo) 
    workbook = openpyxl.load_workbook(arquivo, data_only=True)
    pedido = get_pedido_payload_from_distribuicao(workbook)    
    return pedido

