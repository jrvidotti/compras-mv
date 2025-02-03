# Compras MV - Anvil App

## Dependências

Clone os repositórios necessários para a execução do projeto no diretório pai do projeto:

```bash
git clone ssh://movelabs%40modaverao.com.br@anvil.works:2222/VVGWHXCMACYMXDI5.git tabulator
git clone ssh://movelabs%40modaverao.com.br@anvil.works:2222/UAO767MEG4325KRB.git DataGridJson
git clone https://github.com/anvilistas/anvil-extras.git anvil_extras
```

## Instalação

```bash
# Instalação do ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

# Instalação das dependências
pip install anvil-app-server pandas openpyxl xlsxwriter

# Criação do arquivo de configuração
cp config.yaml.example config.yaml

# Execução do servidor
anvil-app-server --config-file config.yaml
```
