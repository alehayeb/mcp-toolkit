.PHONY: help install install-dev test lint format security clean build docker-build docker-run

help: ## Show this help message
	@echo "MCP ToolKit - Make Commands"
	@echo "=========================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install the package
	pip install -e .

install-dev: ## Install development dependencies
	pip install -r requirements-dev.txt
	pre-commit install

test: ## Run tests
	pytest

test-cov: ## Run tests with coverage
	pytest --cov=mcp_toolkit --cov-report=html --cov-report=term

lint: ## Run linting
	flake8 mcp_toolkit/
	mypy mcp_toolkit/

format: ## Format code
	black mcp_toolkit/
	isort mcp_toolkit/

format-check: ## Check code formatting
	black --check mcp_toolkit/
	isort --check-only mcp_toolkit/

security: ## Run security scans
	bandit -r mcp_toolkit/
	safety check

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: ## Build package
	python -m build

docker-build: ## Build Docker image for development
	docker build -t mcp-toolkit:dev .

docker-run: ## Run MCP ToolKit in Docker
	docker run -it --rm -v /var/run/docker.sock:/var/run/docker.sock -p 8000:8000 mcp-toolkit:dev

pre-commit: ## Run pre-commit hooks
	pre-commit run --all-files

ci: format-check lint test security ## Run all CI checks

dev-setup: install-dev ## Complete development setup
	@echo "Development environment setup complete!"
	@echo "Run 'make help' to see available commands."