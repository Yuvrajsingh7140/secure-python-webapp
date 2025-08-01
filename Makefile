# Makefile for Secure Python Web Application

.PHONY: help install install-dev test test-coverage lint format security-check docker-build docker-run clean

# Default target
help:
	@echo "Available commands:"
	@echo "  install       - Install production dependencies"
	@echo "  install-dev   - Install development dependencies"
	@echo "  test          - Run tests"
	@echo "  test-coverage - Run tests with coverage"
	@echo "  lint          - Run code linting"
	@echo "  format        - Format code"
	@echo "  security-check- Run security checks"
	@echo "  docker-build  - Build Docker image"
	@echo "  docker-run    - Run with Docker Compose"
	@echo "  clean         - Clean up temporary files"

# Python environment
PYTHON := python3
PIP := pip3
VENV := venv

# Create virtual environment
$(VENV)/bin/activate:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip setuptools wheel

# Install production dependencies
install: $(VENV)/bin/activate
	$(VENV)/bin/pip install -r requirements.txt

# Install development dependencies
install-dev: $(VENV)/bin/activate
	$(VENV)/bin/pip install -r requirements-dev.txt

# Run tests
test: install-dev
	$(VENV)/bin/pytest tests/ -v

# Run tests with coverage
test-coverage: install-dev
	$(VENV)/bin/pytest tests/ -v --cov=app --cov-report=html --cov-report=term

# Lint code
lint: install-dev
	$(VENV)/bin/flake8 app/ tests/
	$(VENV)/bin/mypy app/ || true
	$(VENV)/bin/isort --check-only app/ tests/
	$(VENV)/bin/black --check app/ tests/

# Format code
format: install-dev
	$(VENV)/bin/isort app/ tests/
	$(VENV)/bin/black app/ tests/
	$(VENV)/bin/autopep8 --in-place --recursive app/ tests/

# Security checks
security-check: install-dev
	$(VENV)/bin/bandit -r app/ -ll
	$(VENV)/bin/safety check

# Database migrations
migrate: install
	$(VENV)/bin/flask db upgrade

# Start development server
dev: install-dev
	$(VENV)/bin/flask run --debug --host=0.0.0.0 --port=5000

# Start production server
prod: install
	$(VENV)/bin/gunicorn --config gunicorn.conf.py "app.main:create_app()"

# Build Docker image
docker-build:
	docker build -f deployment/docker/Dockerfile -t secure-python-webapp:latest .

# Run with Docker Compose
docker-run:
	cd deployment/docker && docker-compose up --build

# Stop Docker Compose
docker-stop:
	cd deployment/docker && docker-compose down

# Clean up
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/
	rm -rf *.egg-info/

# Setup development environment
setup-dev: install-dev
	$(VENV)/bin/pre-commit install
	@echo "Development environment setup complete!"
	@echo "Activate with: source $(VENV)/bin/activate"

# Deploy to Kubernetes
k8s-deploy:
	kubectl apply -f deployment/kubernetes/
	kubectl rollout status deployment/secure-python-webapp

# Update dependencies
update-deps:
	$(VENV)/bin/pip list --outdated --format=freeze | grep -v "^\-e" | cut -d = -f 1 | xargs -n1 $(VENV)/bin/pip install -U

# Generate requirements
freeze:
	$(VENV)/bin/pip freeze > requirements.txt
