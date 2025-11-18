# https://fastapi.tiangolo.com/deployment/docker/#create-the-fastapi-code
FROM python:3.12-slim AS base

USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl xdg-utils graphviz && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY src/api/requirements.txt /app/api/requirements.txt
RUN pip install --default-timeout=1000 --no-cache-dir -r /app/api/requirements.txt

FROM base AS dev
RUN pip install --no-cache-dir uvicorn[standard] watchdog pytest
COPY . /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 8000

RUN adduser --system --no-create-home nonroot $DOCKER_USER
USER $DOCKER_USER

ENTRYPOINT ["./entrypoint.sh"]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
