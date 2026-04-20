.PHONY: help setup up down logs clean test lint

help:
	@echo "AutoAI OS — Available commands:"
	@echo "  make setup    - Copy .env.example to .env and install deps"
	@echo "  make up       - Start all infrastructure services"
	@echo "  make down     - Stop all services"
	@echo "  make logs     - Tail all service logs"
	@echo "  make clean    - Remove all volumes and containers"
	@echo "  make test     - Run all tests"
	@echo "  make lint     - Run linters across all services"

setup:
	@cp -n .env.example .env || true
	@echo "✅ .env created. Fill in your GROQ_API_KEY and GEMINI_API_KEY"
	@pip install uv 2>/dev/null || true

up:
	@echo "🚀 Starting AutoAI OS infrastructure..."
	@docker compose up -d postgres redis qdrant minio mlflow prometheus grafana
	@echo "✅ Services up:"
	@echo "   Postgres  → localhost:5432"
	@echo "   Redis     → localhost:6379"
	@echo "   Qdrant    → localhost:6333"
	@echo "   MinIO     → localhost:9000 (console: 9001)"
	@echo "   MLflow    → localhost:5000"
	@echo "   Prometheus→ localhost:9090"
	@echo "   Grafana   → localhost:3001  (admin/admin123)"

down:
	@docker compose down

logs:
	@docker compose logs -f

clean:
	@docker compose down -v --remove-orphans
	@echo "🧹 All volumes and containers removed"

test:
	@for svc in services/*/; do \
		if [ -f $$svc/pyproject.toml ]; then \
			echo "Testing $$svc..."; \
			cd $$svc && uv run pytest tests/ -v && cd ../..; \
		fi; \
	done

lint:
	@uv run ruff check services/ shared/
