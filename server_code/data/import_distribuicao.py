import json
import anvil.server
import anvil.users
from anvil.tables import app_tables
import io
import openpyxl
from datetime import datetime

from ..tagone import tagone_post, tagone_get

try:
    from apps.ComprasMV.client_code.utils.pedido.import_distribuicao import (
        get_pedido_payload_from_distribuicao_obs,
    )
except:
    from ..utils.pedido.import_distribuicao import (
        get_pedido_payload_from_distribuicao_obs,
    )


@anvil.server.callable
def import_pedido_distribuicao_obs(arquivo, qtd_zero=True):
    user = anvil.users.get_user()
    content = io.BytesIO(arquivo.get_bytes())
    workbook = openpyxl.load_workbook(content, data_only=True)

    dados_pedido = get_pedido_payload_from_distribuicao_obs(workbook, qtd_zero)
    payload_pedido_produto = dados_pedido["payload_pedido_produto"]

    if not len(payload_pedido_produto["PedidoProduto"]):
        raise Exception("Não há itens a serem importados")

    codigo_pedido = payload_pedido_produto["PedidoProduto"][0]["CodigoPedido"]

    extra_info = []
    for i, pp in enumerate(payload_pedido_produto["PedidoProduto"]):
        extra_info.append(
            {
                "CodigoPedidoProduto": i + 1,
                "CodigoProduto": pp["CodigoProduto"],
                "ObsProduto": pp["ObsProduto"],
            }
        )
        del pp["ObsProduto"]

    # TODO: adicionar observacoes no pedido_info
    pedido_info = app_tables.pedido_info.add_row(
        codigo_pedido=codigo_pedido,
        data_criacao=datetime.now(),
        pedido=payload_pedido_produto,
        extra_info=extra_info,
        status="Iniciado",
        user=user,
    )
    task = anvil.server.launch_background_task(
        "task_import_pedido_distribuicao_obs",
        pedido_info=pedido_info,
        obs_pedido=dados_pedido["obs_pedido"],
        obs_financ=dados_pedido["obs_financ"],
        anotacoes_produtos=dados_pedido["anotacoes_produtos"],
    )

    pedido_info.update(task_id=task.get_id())
    return task


@anvil.server.background_task
def task_import_pedido_distribuicao_obs(
    pedido_info, obs_pedido, obs_financ, anotacoes_produtos
):
    anvil.users.force_login(pedido_info["user"], remember=True)
    try:
        # print
        pedido_atual = backup_pedido_produtos(pedido_info["codigo_pedido"])
        pedido_info.update(
            status="Parcial 1/3: feito backup pedido atual, removendo produtos"
        )
        remove_pedido_produtos(pedido_atual)
        pedido_info.update(
            status="Parcial 2/3: produtos removidos, agora incluindo produtos"
        )
        update_pedido_obs(pedido_info["codigo_pedido"], obs_pedido, obs_financ)
        update_produtos_anotacoes(anotacoes_produtos)
        insert_pedido_produtos(pedido_info["pedido"])
        pedido_info.update(status="Sucesso", data_conclusao=datetime.now())
    except Exception as err:
        pedido_info.update(status=f"Erro: {err}", data_conclusao=datetime.now())
        raise err


def backup_pedido_produtos(codigo_pedido):
    print("backup_pedido_produtos")
    pedido_produtos = get_pedido_by_codigo(codigo_pedido)
    app_tables.backup_pedido.add_row(
        codigo_pedido=codigo_pedido, data_hora=datetime.now(), dados=pedido_produtos
    )
    return pedido_produtos


def remove_pedido_produtos(pedido):
    print("remove_pedido_produtos")
    if len(pedido["PedidoProduto"]):
        payload = {
            "CodigoPedido": pedido["PedidoProduto"][0]["CodigoPedido"],
            "CodigoPedidoProduto": [
                p["CodigoPedidoProduto"] for p in pedido["PedidoProduto"]
            ],
        }
        tagone_post("/PedidoProduto/Deletar", payload)
    else:
        print("Náo há itens a deletar")


def update_pedido_obs(codigo_pedido, obs_pedido, obs_financ):
    print("update_pedido_obs")
    if obs_pedido or obs_financ:
        url = f"""/Pedido
            ?$select=CodigoPedido,CodigoEmpresas,CodigoPessoa,CodigoComprador,DataPedido,CodigoSituacaoPedido,Parcelamento,DescontoProduto,DescontoFinanceiro,DescontoValor,DescontoTotal,ValorPedido,Observacao,ObservacaoFinanceira,DataPrevisao,FreteGratis,DataCriacao,UsuarioCriacao,DataAlteracao,UsuarioAlteracao,BitSincronia,Situacao
            &$filter=CodigoPedido eq {codigo_pedido}"""
        pedidos = tagone_get(url)
        if len(pedidos) != 1:
            raise Exception(f"Erro ao buscar pedido {codigo_pedido}: existe?")
        pedido = pedidos[0]
        pedido["Observacao"] = obs_pedido
        pedido["ObservacaoFinanceira"] = obs_financ
        tagone_post("/Pedido", pedido)


def update_produtos_anotacoes(anotacoes_produtos):
    print("update_produtos_anotacoes")
    codigos_produtos = [k for k, v in anotacoes_produtos.items() if v]
    if len(codigos_produtos) != 0:
        url = f"""/Produto
            ?$select=Anotacao,Situacao,CodigoProduto,NomeProduto,NomeCompleto,Complemento,ReferenciaFabricante,Unidade,CodigoGrupo,CodigoModelo,CodigoMarca,CodigoDepartamento,CodigoClassificacao,CodigoNCM,CodigoTributacaoGrupo,CodigoProdutoTamanhoGrupo,DataCriacao,UsuarioCriacao,DataAlteracao,UsuarioAlteracao,BitSincronia
            &$filter=CodigoProduto in ({','.join(codigos_produtos)})"""
        produtos = tagone_get(url)
        for produto in produtos:
            produto["Anotacao"] = anotacoes_produtos[str(produto["CodigoProduto"])]
            tagone_post("/Produto", produto)


def insert_pedido_produtos(pedido):
    print("insert_pedido_produtos")
    print(pedido)

    try:
        pedidos_produto = pedido["PedidoProduto"]
        if not len(pedidos_produto):
            raise Exception("Não há itens a serem inseridos")
        codigo_pedido = pedidos_produto[0]["CodigoPedido"]
    except:
        raise Exception("Erro ao inserir itens no pedido")

    ret = tagone_post("/PedidoProduto/Gravar", pedido)
    if not isinstance(ret, list):
        ret_tipo = ret.get("Tipo")
        ret_msg = ret.get("Message")
        if ret_tipo == "error":
            raise Exception(ret_msg)
        else:
            print(ret)
            raise Exception("Saída inesperada ao inserir itens!")
    else:
        msg = f"Pedido {codigo_pedido}: qt.itens={len(pedidos_produto)}, qt.inseridos={len(ret)}"
        if len(pedidos_produto) != len(ret):
            raise Exception(f"Erro ao inserir itens! {msg}")
        else:
            print(f"Sucesso ao inserir! {msg}")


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
    pedidos = tagone_get(url)
    if len(pedidos) == 0:
        raise Exception(f"Pedido {codigo_pedido} não encontrado")
    return pedidos[0]
