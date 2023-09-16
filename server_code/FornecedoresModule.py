import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
import anvil.users
from anvil.tables import app_tables
import anvil.tables.query as q
import anvil.tables as tables
import anvil.server

from .utils.auth import check_user_authorisation
from .Globals import AttributeDict
from .Globals.exceptions import ValidationException, NotFoundException
from .Globals.Fornecedor import Fornecedor


@anvil.server.callable
def fornecedor_upsert(id, **data):
    print("fornecedor_upsert")

    check_user_authorisation("fornecedores.write")

    fornecedor = Fornecedor(**data)

    if not fornecedor.is_valid():
        raise ValidationException("Fornecedor invalido")

    return _fornecedor_upsert(id, fornecedor)


def _fornecedor_upsert(id, fornecedor: Fornecedor):
    data = fornecedor.to_json()
    if data.get("_id"):
        del data["_id"]

    if id:
        row = app_tables.fornecedores.get_by_id(id)

        if not row:
            raise NotFoundException(f"Fornecedor não encontrado! ID {id}")

        row.update(**data)
    else:
        row = app_tables.fornecedores.add_row(**data)

    return row.get_id()


@anvil.server.callable
def fornecedor_get_by_id(id):
    check_user_authorisation("fornecedores.read")
    row = app_tables.fornecedores.get_by_id(id)
    if not row:
        raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
    return dict(row)


@anvil.server.callable
def fornecedor_delete(id):
    check_user_authorisation("fornecedores.delete")
    row = app_tables.fornecedores.get_by_id(id)
    if not row:
        raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
    row.delete()


@anvil.server.callable
def fornecedores_get(texto_pesquisa: str = ""):
    check_user_authorisation("fornecedores.read")

    qry = []
    if texto_pesquisa:
        qry = [
            q.any_of(
                nome=q.ilike("%" + texto_pesquisa + "%"),
                cnpj=q.ilike("%" + texto_pesquisa + "%"),
                marcas=q.any_of([texto_pesquisa]),
            )
        ]

    result = []
    for row in app_tables.fornecedores.search(
        *qry,
        tables.order_by("nome"),
    ):
        out = dict(row)
        out["_id"] = row.get_id()
        result.append(out)
    return result


@anvil.server.callable
@anvil.tables.in_transaction
def fornecedores_bulk_upsert(lst):
    print("fornecedores_bulk_upsert")
    check_user_authorisation("fornecedores.write")
    ids = []
    for data in lst:
        id = data.get("_id", None)
        print(id)
        fornecedor = Fornecedor(**data)
        if not fornecedor.is_valid():
            raise ValidationException("Fornecedor invalido: " + str(fornecedor.get_errors()))
        ids.append(_fornecedor_upsert(id, fornecedor))

    return ids


@anvil.server.callable
def fornecedores_bulk_delete():
    check_user_authorisation("fornecedores.delete")
    for row in app_tables.fornecedores.search():
        row.delete()
