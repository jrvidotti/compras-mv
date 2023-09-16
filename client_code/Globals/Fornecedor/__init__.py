import anvil.server


from .. import AttributeDict

if anvil.server.context.type != "uplink":
    from anvil_extras import zod as z
    from anvil_extras.persistence import persisted_class
    from .schema import fornecedor_schema


class Fornecedor(AttributeDict):
    def __init__(self, **data):
        for key, value in data.items():
            self[key] = value
        self.parse_error = None

    @property
    def nome_cnpj(self):
        return f"{self.nome} - {self.cnpj}"

    def is_valid(self):
        if anvil.server.context.type == "uplink":
            raise Exception("is_valid() is not available on uplink")
        try:
            fornecedor_schema.parse(self.to_json())
            return True
        except z.ParseError as e:
            self.parse_error = e
            return False

    def get_errors(self):
        return {".".join(issue.path): issue.message for issue in self.parse_error.issues}

    def to_json(self):
        json = {
            "_id": self.get("_id"),
            "nome": self.get("nome"),
            "cnpj": self.get("cnpj"),
            "marcas": self.get("marcas"),
        }
        return json

    @classmethod
    def from_json(cls, json):
        fornecedor = Fornecedor(
            _id=json["_id"],
            nome=json["nome"],
            cnpj=json["cnpj"],
            marcas=json["marcas"],
        )
        return fornecedor

    @classmethod
    def get_by_id(cls, id):
        data = anvil.server.call("fornecedor_get_by_id", id=id)
        fornecedor = cls.from_json(data)
        fornecedor._id = id
        return fornecedor

    def save(self):
        json_data = self.to_json()
        id = json_data.get("_id")
        if id:
            del json_data["_id"]
        self._id = anvil.server.call("fornecedor_upsert", id=id, **json_data)

    def delete(self):
        id = self.get("_id")
        if id:
            anvil.server.call("fornecedor_delete", id=id)


class Fornecedores(AttributeDict):
    def __init__(self):
        self.list = []

    def get(self, texto_pesquisa: str = ""):
        json_data = anvil.server.call("fornecedores_get", texto_pesquisa=texto_pesquisa)
        self.list = [Fornecedor(**fornecedor) for fornecedor in json_data]
        return self.list

    def save(self):
        ids = anvil.server.call("fornecedores_bulk_upsert", lst=[fornecedor.to_json() for fornecedor in self.list])
        for fornecedor, id in zip(self.list, ids):
            fornecedor._id = id

    def delete_all(self):
        anvil.server.call("fornecedores_bulk_delete")
        self.list = []
