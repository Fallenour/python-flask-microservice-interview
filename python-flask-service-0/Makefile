.PHONY: up build down logs test

build:
	docker compose build

up:
	cp -n .env.example .env || true
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

test:
	pytest -q
