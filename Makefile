COMPOSE_LOCAL := docker compose -f docker-compose.yml -f docker-compose.local.yml
COMPOSE_MANAGED := docker compose -f docker-compose.yml

.PHONY: dev demo up down up-managed down-managed logs test format

dev:
	uv run poe dev

demo:
	uv run python scripts/run_graph_demo.py

up:
	$(COMPOSE_LOCAL) up --build -d

down:
	$(COMPOSE_LOCAL) down

up-managed:
	$(COMPOSE_MANAGED) up --build -d

down-managed:
	$(COMPOSE_MANAGED) down

logs:
	$(COMPOSE_LOCAL) logs -f

test:
	uv run pytest

format:
	uv run poe format
