FROM python:3.14-slim AS builder
ARG POETRY_GROUP
ENV POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1

RUN pip install --no-cache-dir "poetry>=2.2,<3"

WORKDIR /app
COPY pyproject.toml poetry.lock README.md ./
RUN poetry lock
RUN poetry install --no-root --with ${POETRY_GROUP}

FROM python:3.14-slim
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH=/src \
    PYTHONUNBUFFERED=1

COPY --from=builder /app/.venv /app/.venv
COPY configs ./configs
COPY src/configuration ./src/configuration
COPY src/connection ./src/connection
COPY src/web_scraping ./src/web_scraping
COPY .env.docker ./.env
ENV PYTHONPATH="/app/src"

RUN apt-get update && apt-get install -y --no-install-recommends libpq5

CMD ["python", "-m", "src.web_scraping.etl.websites"]
CMD ["python", "-m", "src.web_scraping.etl.products"]