.PHONY: test-frontend test fastapi certs-install

ifneq (,$(wildcard ./.env))
include .env
export
endif

FRONTEND_DIR=src/frontend
COMPOSE := docker compose

up:
	$(COMPOSE) --profile dev up -d --build

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) down && $(COMPOSE) --profile dev up -d

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

rebuild:
	$(COMPOSE) build --no-cache

clean:
	$(COMPOSE) down -v

fmt:
	ruff format .

lint:
	ruff check . --fix

test: test-api
test-api:
	$(COMPOSE) --env-file .env run --rm api pytest -v
api-generate-migration:
	docker exec --env-file .env -it api alembic revision --autogenerate -m "$(REV_NAME)"
api-migrate:
	docker exec --env-file .env -it api alembic upgrade head

test-frontend:
	npm --prefix $(FRONTEND_DIR) run test

certs-install:
	script/install-local-certs.sh

