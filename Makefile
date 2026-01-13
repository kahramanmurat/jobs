.PHONY: help install setup-db run-pipeline run-dashboard docker-build docker-up docker-down test clean

help:
	@echo "Job Market Analytics - Available Commands"
	@echo "=========================================="
	@echo "install          - Install Python dependencies"
	@echo "setup-db         - Setup database schema"
	@echo "run-pipeline     - Run ETL pipeline"
	@echo "run-dashboard    - Run Streamlit dashboard"
	@echo "docker-build     - Build Docker images"
	@echo "docker-up        - Start Docker containers"
	@echo "docker-down      - Stop Docker containers"
	@echo "test             - Run tests"
	@echo "clean            - Clean temporary files"

install:
	pip install -r requirements.txt

setup-db:
	psql -h localhost -U postgres -d job_market_db -f sql/schema.sql

run-pipeline:
	python -m src.orchestration.main_flow

run-dashboard:
	streamlit run src/dashboard/app.py

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
