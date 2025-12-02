.PHONY: migrate-up migrate-down migrate-revision install test

install:
	pip install -r requirements.txt

migrate-revision:
	alembic revision --autogenerate -m "$(message)"

migrate-up:
	alembic upgrade head

migrate-down:
	alembic downgrade -1

test:
	pytest tests/ -v

run:
	uvicorn app.main:app --reload --port 8000

