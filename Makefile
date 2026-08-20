.PHONY: install seed run run-local-qwen run-local-llama check-local-model test lint eval docker-build docker-run clean

PYTHON ?= python3
PIP ?= $(PYTHON) -m pip
UVICORN ?= uvicorn
PYTEST ?= pytest
RUFF ?= ruff

install:
	@echo "Installing dependencies from requirements-dev.txt..."
	$(PIP) install -r requirements-dev.txt

seed:
	@echo "Seeding SQLite database..."
	$(PYTHON) scripts/seed_db.py

run:
	@echo "Starting Agentic Resolution Engine API on port 8000..."
	$(UVICORN) app.main:app --host 0.0.0.0 --port 8000 --reload

run-local-qwen:
	@echo "Starting with Qwen local model config..."
	@if [ -f .env.local.qwen.example ]; then \
		cp .env.local.qwen.example .env; \
	fi
	$(PYTHON) scripts/check_local_model.py
	$(UVICORN) app.main:app --host 0.0.0.0 --port 8000 --reload

run-local-llama:
	@echo "Starting with Llama local model config..."
	@if [ -f .env.local.llama.example ]; then \
		cp .env.local.llama.example .env; \
	fi
	$(PYTHON) scripts/check_local_model.py
	$(UVICORN) app.main:app --host 0.0.0.0 --port 8000 --reload

check-local-model:
	@echo "Checking local model connectivity..."
	$(PYTHON) scripts/check_local_model.py

test:
	@echo "Running test suite..."
	$(PYTEST) tests/ -v

lint:
	@echo "Running ruff linter..."
	$(RUFF) check app/ tests/ scripts/

eval:
	@echo "Executing golden case evaluations..."
	$(PYTHON) scripts/run_eval.py

docker-build:
	@echo "Building Docker image..."
	docker build -t agentic-resolution-engine:latest .

docker-run:
	@echo "Running Docker container on port 8000..."
	docker run -p 8000:8000 --env-file .env agentic-resolution-engine:latest

clean:
	@echo "Cleaning up generated files and caches..."
	rm -rf __pycache__ .pytest_cache .ruff_cache htmlcov .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -f data/app.db data/traces.jsonl
