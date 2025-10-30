.PHONY: help install docker-build validate validate-file validate-llm build build-single clean demo logs test

# Colors for output
CYAN = \033[0;36m
GREEN = \033[0;32m
YELLOW = \033[0;33m
RED = \033[0;31m
NC = \033[0m # No Color

help: ## Show this help message
	@echo "$(CYAN)TTRPG LaTeX Builder - Available Commands$(NC)\n"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# Installation
install: ## Install Python dependencies
	@echo "$(CYAN)Installing dependencies...$(NC)"
	@uv pip install .
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

docker-build: ## Build Docker image for LaTeX compilation
	@echo "$(CYAN)Building Docker image...$(NC)"
	@docker build -t ttrpg-latex:latest .
	@echo "$(GREEN)✓ Docker image built: ttrpg-latex:latest$(NC)"

# Validation
validate: ## Validate all markdown files
	@echo "$(CYAN)Validating all files...$(NC)"
	@python3 validate.py
	@echo "$(GREEN)✓ Validation complete$(NC)"

validate-file: ## Validate single file (use FILE=input_md/PointsOfLight-00.md)
	@if [ -z "$(FILE)" ]; then \
		echo "$(RED)Error: FILE not specified$(NC)"; \
		echo "Usage: make validate-file FILE=input_md/PointsOfLight-00.md"; \
		exit 1; \
	fi
	@echo "$(CYAN)Validating $(FILE)...$(NC)"
	@python3 validate.py --file $(FILE)

validate-llm: ## Validate with LLM-assisted checks
	@echo "$(CYAN)Validating with LLM support...$(NC)"
	@python3 validate.py --llm
	@echo "$(GREEN)✓ LLM validation complete$(NC)"

# Building
build: ## Build complete PDF from all files
	@echo "$(CYAN)Building complete PDF...$(NC)"
	@python3 build.py
	@if [ -f build/output.pdf ]; then \
		SIZE=$$(du -h build/output.pdf | cut -f1); \
		echo "$(GREEN)✓ PDF generated: build/output.pdf ($$SIZE)$(NC)"; \
	else \
		echo "$(RED)✗ PDF generation failed$(NC)"; \
		exit 1; \
	fi

build-single: ## Build single file PDF (use FILE=input_md/PointsOfLight-00.md)
	@if [ -z "$(FILE)" ]; then \
		echo "$(RED)Error: FILE not specified$(NC)"; \
		echo "Usage: make build-single FILE=input_md/PointsOfLight-00.md"; \
		exit 1; \
	fi
	@echo "$(CYAN)Building PDF from $(FILE)...$(NC)"
	@python3 build.py --file $(FILE) --skip-validation
	@if [ -f build/output.pdf ]; then \
		SIZE=$$(du -h build/output.pdf | cut -f1); \
		echo "$(GREEN)✓ PDF generated: build/output.pdf ($$SIZE)$(NC)"; \
	else \
		echo "$(RED)✗ PDF generation failed$(NC)"; \
		exit 1; \
	fi

# Cleaning
clean: ## Clean build artifacts and cache
	@echo "$(CYAN)Cleaning artifacts...$(NC)"
	@rm -rf build/output.* build/test.* build/texput.log
	@rm -rf converter/__pycache__ validator/__pycache__
	@rm -rf .pytest_cache __pycache__
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

clean-all: clean ## Clean everything including Docker images
	@echo "$(CYAN)Cleaning all (including Docker)...$(NC)"
	@docker rmi ttrpg-latex:latest 2>/dev/null || true
	@echo "$(GREEN)✓ Full cleanup complete$(NC)"

# Development
demo: ## Run demo to show project capabilities
	@echo "$(CYAN)Running demo...$(NC)"
	@python3 demo_build.py

logs: ## Show last 50 lines of conversion log
	@if [ ! -f build/logs/converter.log ]; then \
		echo "$(YELLOW)No log file found$(NC)"; \
	else \
		echo "$(CYAN)Recent logs:$(NC)"; \
		tail -50 build/logs/converter.log; \
	fi

validation-report: ## Show validation report
	@if [ ! -f build/validation_report.json ]; then \
		echo "$(YELLOW)No validation report found. Run 'make validate' first$(NC)"; \
	else \
		echo "$(CYAN)Validation Report:$(NC)"; \
		python3 -m json.tool build/validation_report.json | head -50; \
	fi

test: ## Run basic tests
	@echo "$(CYAN)Running tests...$(NC)"
	@if [ ! -d tests ]; then \
		echo "$(YELLOW)No tests directory found$(NC)"; \
		echo "$(CYAN)Checking Ollama connection...$(NC)"; \
		@python3 -c "from converter.ollama_client import OllamaClient; c = OllamaClient('http://172.20.180.215:11434/v1', 'gemma3:27b'); print('✓ Ollama API healthy' if c.health_check() else '✗ Ollama API not available')" 2>/dev/null || echo "$(RED)✗ Cannot connect to Ollama$(NC)"; \
	else \
		pytest tests/ -v; \
	fi

# Git operations
commit-demo: clean ## Commit demo (test only)
	@echo "$(YELLOW)This is a demo command only$(NC)"
	@git status

status: ## Show project status
	@echo "$(CYAN)Project Status:$(NC)"
	@echo "Branch: $$(git branch --show-current)"
	@echo "Commits: $$(git log --oneline | wc -l)"
	@echo "Files changed: $$(git status -s | wc -l)"
	@echo "\n$(CYAN)Artifacts:$(NC)"
	@if [ -f build/output.pdf ]; then \
		SIZE=$$(du -h build/output.pdf | cut -f1); \
		echo "PDF: $$SIZE"; \
	fi
	@if [ -f build/validation_report.json ]; then \
		ISSUES=$$(python3 -c "import json; print(json.load(open('build/validation_report.json')).get('total_issues', 0))" 2>/dev/null); \
		echo "Validation Issues: $$ISSUES"; \
	fi

# Useful shortcuts
v: validate ## Short alias for validate
b: build ## Short alias for build
c: clean ## Short alias for clean

# Default target
.DEFAULT_GOAL := help
