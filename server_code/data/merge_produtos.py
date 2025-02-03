import anvil.server
import anvil.secrets
import anvil.users
import anvil.tables as tables
from anvil.tables import app_tables
import datetime
import json

try:
    from apps.ComprasMV.server_code.tagone import tagone_get, tagone_http
except:
    from ..tagone import tagone_get, tagone_http

DEBUG = False


@anvil.server.callable
def get_client_tasks_merge_produto():
    return app_tables.tasks_merge_produto.client_readable(user=anvil.users.get_user())


@anvil.server.callable
def tagone_merge_produtos(codigo_origem: int, codigo_destino: int):
    # 1) Busca produtos estoque dos produtos de origem e destino.
    produtos_estoque = get_produtos_estoque(codigo_origem)
    produtos_estoque_destino = get_produtos_estoque(codigo_destino)

    # 2) Verifica se todos existem todos os NomeProdutoEstoque do produto de origem no produto de destino. Mapeia códigos de produto de origem para produto de destino .
    for pe in produtos_estoque:
        if pe["NomeProdutoEstoque"] not in [
            pe["NomeProdutoEstoque"] for pe in produtos_estoque_destino
        ]:
            raise Exception(
                f"Produto de destino não possui o NomeProdutoEstoque {pe['NomeProdutoEstoque']}"
            )

    # 3) Lista todos os códigos de barra do produto de origem.
    codigos_barra = get_codigos_barra(
        [pe["CodigoProdutoEstoque"] for pe in produtos_estoque]
    )

    task = app_tables.tasks_merge_produto.add_row(
        codigo_origem=codigo_origem,
        codigo_destino=codigo_destino,
        produtos_estoque=produtos_estoque,
        produtos_estoque_destino=produtos_estoque_destino,
        codigos_barra=codigos_barra,
        user=anvil.users.get_user(),
        data_criacao=datetime.datetime.now(),
        status="Iniciado",
    )

    anvil.server.launch_background_task(
        "task_merge_produtos", task.get_id(), test_only=DEBUG
    )


@anvil.server.background_task
def task_merge_produtos(task_id, test_only=False):
    task = app_tables.tasks_merge_produto.get_by_id(task_id)
    anvil.users.force_login(task["user"], remember=True)

    map_origem_destino = {
        pe["CodigoProdutoEstoque"]: [
            {
                "codigo_produto_estoque": pe_dest["CodigoProdutoEstoque"],
                "codigo_produto": pe_dest["CodigoProduto"],
            }
            for pe_dest in task["produtos_estoque_destino"]
            if pe["NomeProdutoEstoque"] == pe_dest["NomeProdutoEstoque"]
        ][0]
        for pe in task["produtos_estoque"]
    }

    http_cmds = []

    for cb in task["codigos_barra"]:
        # 4) Remove os códigos de barra do produto de origem
        http_cmds.append(http_del_codigo_barra(cb["CodigoProdutoEstoqueReferencia"]))

        # 5) Insere os códigos de barra no produto de estoque
        http_cmds.append(
            http_insert_codigo_barra(
                cb["CodigoProdutoEstoqueReferencia"],
                map_origem_destino[cb["CodigoProdutoEstoque"]][
                    "codigo_produto_estoque"
                ],
            )
        )

    for pe in task["produtos_estoque"]:
        for emp in pe["EstoqueEmpresa"]:
            # 6) Faz saída de estoque do produto de origem.
            # Mesmo que estoque esteja 0, faz o lançamento para constar no histórico de ajuste.
            # Modelo de obs: "ESTOQUE ENVIADO PARA PRODUTO ESTOQUE <CODIGO_DESTINO>"
            http_cmds.append(
                http_insert_ajuste_estoque(
                    codigo_produto_estoque=pe["CodigoProdutoEstoque"],
                    codigo_produto=pe["CodigoProduto"],
                    codigo_empresa=emp["CodigoEmpresa"],
                    quantidade=-emp["QuantidadeEstoque"],
                    observacao=f"ESTOQUE ENVIADO PARA PRODUTO ESTOQUE {task['codigo_destino']}",
                )
            )

            # 7) Faz entrada de estoque do produto de destino.
            # Modelo de obs: "ESTOQUE RECEBIDO DO PRODUTO ESTOQUE <CODIGO_ORIGEM>"
            http_cmds.append(
                http_insert_ajuste_estoque(
                    codigo_produto_estoque=map_origem_destino[
                        pe["CodigoProdutoEstoque"]
                    ]["codigo_produto_estoque"],
                    codigo_produto=map_origem_destino[pe["CodigoProdutoEstoque"]][
                        "codigo_produto"
                    ],
                    codigo_empresa=emp["CodigoEmpresa"],
                    quantidade=emp["QuantidadeEstoque"],
                    observacao=f"ESTOQUE RECEBIDO DO PRODUTO ESTOQUE {task['codigo_origem']}",
                )
            )

    # 8) Atualiza o produto de origem para inativo e adiciona observação "PRODUTO MESCLADO COM 143210".
    http_cmds.append(
        http_altera_produto(
            task["codigo_origem"],
            f"PRODUTO MESCLADO COM {task['codigo_destino']}",
            False,
        )
    )
    http_cmds.append(
        http_altera_produto(
            task["codigo_destino"],
            f"PRODUTO DE ORIGEM {task['codigo_origem']} MESCLADO COM ESTE",
            True,
        )
    )

    task["http_commands"] = http_cmds
    task.update(http_commands=http_cmds, status="Comandos HTTP gerados")

    tagone_url = anvil.secrets.get_secret("TAGONE_BASE_URL")
    http_cmd_str = ""
    try:
        for cmd in http_cmds:
            if test_only:
                http_cmd_str += "###\n"
                http_cmd_str += f"{cmd[0]} {tagone_url}{cmd[1]}\n"
                if cmd[0] == "POST":
                    http_cmd_str += "content-type: application/json;charset=UTF-8\n\n"
                    http_cmd_str += json.dumps(cmd[2], indent=4)
                    http_cmd_str += "\n"
                http_cmd_str += "\n"
            else:
                tagone_http(*cmd)

        if test_only:
            task.update(
                http_cmd_str=http_cmd_str, status="Teste finalizado", sucesso=True
            )
        else:
            task.update(status="Finalizado", sucesso=True)
    except Exception as e:
        print(f"Ocorreu um erro ao executar o comando HTTP: {cmd}")
        print(str(e))
        task.update(status=f"Finalizado com erro: {e}", erro=True)


def get_produtos_estoque(codigo_produto: int):
    url = f"""/ProdutoEstoque
        ?$filter=CodigoProduto eq {codigo_produto} and Situacao eq true
        &$select=CodigoProduto,CodigoProdutoEstoque,NomeProdutoEstoque
        &$expand=EstoqueEmpresa($select=CodigoEmpresa,QuantidadeEstoque,QuantidadeDefeito,QuantidadeConsignado;$filter=Situacao eq true)"""
    return tagone_http("GET", url, None)


def get_codigos_barra(codigos_produto_estoque: list):
    codigos_str = ",".join([str(codigo) for codigo in codigos_produto_estoque])
    url = f"""/ProdutoEstoqueReferencia
        ?$filter=CodigoProdutoEstoque in ({codigos_str})
        &$select=CodigoProdutoEstoque,CodigoProdutoEstoqueReferencia"""
    return tagone_http("GET", url, None)


def http_del_codigo_barra(codigo_barra: str):
    url = f"""/ProdutoEstoqueReferencia('{codigo_barra}')"""
    return ("DELETE", url, None)


def http_insert_codigo_barra(codigo_barra: str, codigo_produto_estoque: int):
    url = f"""/ProdutoEstoqueReferencia"""
    payload = {
        "CodigoProdutoEstoque": codigo_produto_estoque,
        "CodigoProdutoEstoqueReferencia": codigo_barra,
        "Situacao": False,
    }
    return ("POST", url, payload)


def http_insert_ajuste_estoque(
    codigo_produto_estoque: int,
    codigo_produto: int,
    codigo_empresa: int,
    quantidade: int,
    observacao: str,
):
    iso_date = f"{datetime.datetime.now().isoformat()}Z"
    payload = {
        "CodigoEstoqueAjuste": 0,
        "CodigoEmpresa": codigo_empresa,
        "CodigoProduto": codigo_produto,
        "CodigoProdutoEstoque": codigo_produto_estoque,
        "QuantidadeAjuste": quantidade,
        "ObservacaoAjuste": observacao,
        "CodigoEstoqueAjusteTipo": 1,
        "DataHoraAjusteEstoque": iso_date,
        "DataAjusteEstoque": iso_date,
        "Entrada": False,
        "QuantidadeEstoque": 0,
        "QuantidadeSaldo": 0,
        "Defeito": False,
        "EnumEstoqueAjusteTipo": "Ajuste",
        "DataCriacao": iso_date,
        "DataAlteracao": iso_date,
        "BitSincronia": 0,
        "Situacao": True,
    }
    url = f"""/EstoqueAjuste"""
    return ("POST", url, payload)


def http_altera_produto(codigo_produto: int, inclui_anotacao: str, situacao: bool):
    produto = tagone_get(f"/Produto({codigo_produto})")
    produto["Situacao"] = situacao
    produto["Anotacao"] = (
        (produto["Anotacao"] or "") + " " + (inclui_anotacao or "")
    ).strip()
    url = f"/Produto"
    return ("POST", url, produto)
