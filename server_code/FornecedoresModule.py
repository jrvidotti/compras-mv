import json
import anvil.secrets
import anvil.google.auth, anvil.google.drive, anvil.google.mail
import anvil.users
from anvil.tables import app_tables
import anvil.tables.query as q
import anvil.tables as tables
import anvil.server


try:
    from apps.ComprasMV.client_code.Globals.auth import check_user_authorisation
    from apps.ComprasMV.client_code.Globals.Fornecedor import Contato, Fornecedor
    from apps.ComprasMV.client_code.Globals.DataRow import ValidationErrors
    from apps.ComprasMV.client_code.Globals.exceptions import NotFoundException
except:
    from .Globals.auth import check_user_authorisation
    from .Globals.Fornecedor import Contato, Fornecedor
    from .Globals.DataRow import ValidationErrors
    from .Globals.exceptions import NotFoundException


@anvil.server.callable
def fornecedor_list(search_text: str = "", order_by: list = []):
    check_user_authorisation("fornecedores.read")
    rows = app_tables.fornecedores.search(
        q.any_of(
            nome=q.ilike("%" + search_text + "%"),
            cnpj=q.ilike("%" + search_text + "%"),
            marcas=q.any_of([search_text]),
        ),
        *[tables.order_by(**item) for item in order_by],
    )
    result = []
    for row in rows:
        out = Fornecedor(**dict(row))
        out["id"] = row.get_id()
        result.append(out)
    return result


@anvil.server.callable
def fornecedor_get(id):
    # print(f"fornecedor_get, id: {id}")
    check_user_authorisation("fornecedores.read")
    row = app_tables.fornecedores.get_by_id(id)
    if not row:
        raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
    f = Fornecedor(**dict(row))
    f.id = id
    return f


@anvil.server.callable
def fornecedor_save(fornecedor: Fornecedor):
    # print("fornecedor_save")
    check_user_authorisation(["fornecedores.create", "fornecedores.update"])
    try:
        fornecedor.validate()
    except ValidationErrors as e:
        print(e.errors)
        raise e
    json_data = json.loads(json.dumps(fornecedor))
    id = None
    if "id" in json_data:
        id = json_data.pop("id")
    if not id:
        check_user_authorisation("fornecedores.create")
        row = app_tables.fornecedores.add_row(**json_data)
    else:
        check_user_authorisation("fornecedores.update")
        row = app_tables.fornecedores.get_by_id(id)
        row.update(**json_data)
    return row.get_id()


@anvil.server.callable
def fornecedor_delete(id):
    check_user_authorisation("fornecedores.delete")
    row = app_tables.fornecedores.get_by_id(id)
    if not row:
        raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
    row.delete()


#     try:
#         fornecedor.is_valid()
#     except ParseError as e:
#         raise ValidationException("Fornecedor invalido")

#     return _fornecedor_upsert(fornecedor)


# @anvil.server.callable
# def fornecedor_upsert(**data):
#     print("fornecedor_upsert")

#     check_user_authorisation("fornecedores.write")
#     fornecedor = Fornecedor(**data)

#     try:
#         fornecedor.is_valid()
#     except ParseError as e:
#         raise ValidationException("Fornecedor invalido")

#     return _fornecedor_upsert(fornecedor)


# def _fornecedor_upsert(fornecedor: Fornecedor):
#     print(f"_fornecedor_upsert, fornecedor: {fornecedor}")
#     if fornecedor.id:
#         row = app_tables.fornecedores.get_by_id(fornecedor.id)

#         if not row:
#             raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
#         row.update(**fornecedor.to_json())
#     else:
#         row = app_tables.fornecedores.add_row(**fornecedor.to_json())

#     fornecedor.id = row.get_id()
#     print(f"fornecedor.id: {fornecedor.id}")

#     return fornecedor.id


# @anvil.server.callable
# def fornecedor_get_by_id(id):
#     check_user_authorisation("fornecedores.read")
#     row = app_tables.fornecedores.get_by_id(id)
#     if not row:
#         raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
#     return dict(row)


# @anvil.server.callable
# def fornecedor_delete(id):
#     check_user_authorisation("fornecedores.delete")
#     row = app_tables.fornecedores.get_by_id(id)
#     if not row:
#         raise NotFoundException(f"Fornecedor não encontrado! ID {id}")
#     row.delete()


# @anvil.server.callable
# def fornecedores_get(texto_pesquisa: str = ""):
#     check_user_authorisation("fornecedores.read")

#     qry = []
#     if texto_pesquisa:
#         qry = [
#             q.any_of(
#                 nome=q.ilike("%" + texto_pesquisa + "%"),
#                 cnpj=q.ilike("%" + texto_pesquisa + "%"),
#                 marcas=q.any_of([texto_pesquisa]),
#             )
#         ]

#     result = []
#     for row in app_tables.fornecedores.search(
#         *qry,
#         tables.order_by("nome"),
#     ):
#         out = dict(row)
#         out["_id"] = row.get_id()
#         result.append(out)
#     return result


# @anvil.server.callable
# @anvil.tables.in_transaction
# def fornecedores_bulk_upsert(lst):
#     print("fornecedores_bulk_upsert")
#     check_user_authorisation("fornecedores.write")
#     ids = []
#     for data in lst:
#         id = data.get("_id", None)
#         print(id)
#         fornecedor = Fornecedor(**data)
#         if not fornecedor.is_valid():
#             raise ValidationException("Fornecedor invalido: " + str(fornecedor.get_errors()))
#         ids.append(_fornecedor_upsert(id, fornecedor))

#     return ids


# @anvil.server.callable
# def fornecedores_bulk_delete():
#     check_user_authorisation("fornecedores.delete")
#     for row in app_tables.fornecedores.search():
#         row.delete()
