FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y default-jdk

COPY ./Compras_MV/requirements.txt ./requirements.txt
RUN pip install --upgrade pip && \
  pip install -r requirements.txt

RUN anvil-app-server; exit 0

COPY ./Compras_MV ./Compras_MV/
COPY ./anvil_extras ./anvil_extras/
COPY ./DataGridJson ./DataGridJson/
COPY ./tabulator ./tabulator/

WORKDIR /app/Compras_MV

CMD ["sh", "-c", "anvil-app-server --config-file config.yaml --origin \"$ORIGIN_URL\" --port 3030 --disable-tls --database \"$DATABASE_URL\" --encryption-key COOKIE_KEY=\"$COOKIE_KEY\" --secret IMAGE_BASE_URL=\"$IMAGE_BASE_URL\" --secret TAGONE_BASE_URL=\"$TAGONE_BASE_URL\" --secret TAGONE_DOMAIN=\"$TAGONE_DOMAIN\" --secret TEST_USER=\"$TEST_USER\" --secret TEST_PASSWORD=\"$TEST_PASSWORD\""]
