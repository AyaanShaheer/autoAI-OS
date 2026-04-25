.PHONY: up down build logs test clean

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build --parallel

logs:
	docker compose logs -f --tail=50

test:
	source venv/bin/activate && python3 test_mlops.py

health:
	curl -s http://localhost:8000/health | python3 -m json.tool

clean:
	docker compose down -v
	rm -rf /tmp/autoai-generated

dev-agents:
	@echo "Start 5 terminals manually or use tmux"
	@echo "See STARTUP.md for commands"
