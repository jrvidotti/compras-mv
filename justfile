build:
  docker build .. -f Dockerfile -t movelabsbr/anvil-compras-mv && docker push movelabsbr/anvil-compras-mv

run:
  anvil-app-server --config-file config.local.yaml 