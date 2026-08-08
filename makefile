.PHONY: help install run-api run-mcp run-ui test lint docker-up docker-down

help:
	@echo "Available commands:"
	@echo "  make install     - Install all Python dependencies"
	@echo "  make run-api     - Launch the Alarm API & CMMS Backend Simulator"
	@echo "  make run-mcp     - Launch the Candidate FastMCP Server"
	@echo "  make run-ui      - Launch the Streamlit Copilot Interface"
	@echo "  make test        - Run the full PyTest suite (Unit, MCP, RAG, E2E)"
	@echo "  make docker-up   - Launch the entire solution via Docker Compose"

install:
	pip install --upgrade pip
	pip install -r requirements.txt

run-api:
	python connectors/alarm_api_simulator.py

run-mcp:
	python mcp-servers/alarm-management/server.py

run-ui:
	streamlit run apps/frontend/app.py

test:
	pytest tests/ -v -s

lint:
	ruff check .

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down -v