.PHONY: test-frontend test fastapi certs-install api-generate-migration api-migrate api-seed api-truncate api-regenerate api-db-schema api-class-diagram ci

ifneq (,$(wildcard ./.env))
include .env
export
endif

COMPOSE := docker compose

up:
	$(COMPOSE) --profile dev up -d --build

down:
	$(COMPOSE) down

down-v:
	$(COMPOSE) down -v

restart:
	$(COMPOSE) down && $(COMPOSE) --profile dev up -d

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

db:
	$(COMPOSE) exec -it db psql -h localhost -U privateer -p 5432

rebuild:
	$(COMPOSE) build --no-cache

clean:
	$(COMPOSE) down -v

fmt:
	ruff format .

lint:
	ruff check . --fix
frontend-fmt:
	docker exec --env-file .env -it frontend npm --prefix /app run -s format

test: test-api
test-api:
	$(COMPOSE) --env-file .env run --rm api pytest -v --import-mode=importlib
api-generate-migration:
	docker exec --env-file .env -it api alembic revision --autogenerate -m "$(REV_NAME)"
api-migrate:
	docker exec --env-file .env -it api alembic upgrade heads
api-migrate-down:
	docker exec --env-file .env -it api alembic downgrade $(REV)
api-regenerate:
	docker exec --env-file .env -it api python3 main.py --script regenerate_db
api-truncate:
	docker exec --env-file .env -it api python3 main.py --script truncate
api-seed:
	docker exec --env-file .env -it api python3 main.py --script seed
api-db-schema:
	docker exec --env-file .env -it api python3 main.py --schemas
api-class-diagram:
	pyreverse -o puml -p main src/api
test-frontend:
	docker exec --env-file .env -it frontend npm --prefix /app run test
frontend-install:
	docker exec --env-file .env -it frontend npm --prefix /app install

certs-install:
	script/install-local-certs.sh

check:
	ruff format . --check
	ruff check .

ci: check test-frontend test-api

close:
	script/close.sh
