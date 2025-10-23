.PHONY: test-frontend test fastapi

FRONTEND_DIR=src/frontend

fastapi:
	fastapi dev src/api/main.py

test: 
	pytest

test-frontend:
	npm --prefix $(FRONTEND_DIR) run test
