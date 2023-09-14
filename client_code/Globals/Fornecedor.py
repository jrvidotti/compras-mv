import anvil.server

from . import AttributeDict


class Fornecedores(AttributeDict):
    def __init__(self):
        self.fornecedores = []

    def add_fornecedor(self, nome, cnpj):
        fornecedor = Fornecedor(nome, cnpj)
        self.fornecedores.append(fornecedor)
        return fornecedor

    def save(self):
        json_data = [fornecedor.to_json() for fornecedor in self.fornecedores]
        anvil.server.call("fornecedores_save", data=json_data)

    def load(self):
        json_data = anvil.server.call("fornecedores_load")
        self.fornecedores = [Fornecedor(fornecedor) for fornecedor in json_data]


class Fornecedor(AttributeDict):
    def __init__(self, nome, cnpj):
        self.nome = nome
        self.cnpj = cnpj
        # self.candies = []

    # def add_candy(self, candy):
    #     self.candies.append(Candy(color, shape))

    @property
    def nome_cnpj(self):
        return f"{self.nome} - {self.cnpj}"

    def to_json(self):
        json = {
            "nome": self.nome,
            "cnpj": self.cnpj,
        }
        return json

    @classmethod
    def from_json(cls, json):
        fornecedor = Fornecedor(
            nome=json["nome"],
            cnpj=json["cnpj"],
        )
        # for candy_json in json["candies"]:
        #     fornecedor.add_candy(Candy.from_json(candy_json))
        return fornecedor


fornecedores = Fornecedores()
