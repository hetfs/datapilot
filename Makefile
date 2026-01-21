# =============================================================================
# DataPilot Makefile
# =============================================================================
# Unified developer workflow for setup, linting, testing, building,
# GUI validation, and publishing.
# =============================================================================

SHELL := /bin/bash
.ONESHELL:
.DEFAULT_GOAL := help

# =============================================================================
# 🎯 CONFIGURATION
# =============================================================================
PROJECT_NAME := datapilot
PACKAGE_NAME := src/datapilot
TEST_DIR := tests
DOCS_DIR := docs
BUILD_DIR := dist

PYTHON := python
PIP := pip
PYTEST := pytest
BLACK := black
ISORT := isort
FLAKE8 := flake8
MYPY := mypy
PRE_COMMIT := pre-commit
TWINE := twine

PYTEST_OPTS := -ra --strict-markers --strict-config

# =============================================================================
# 🎨 COLORS
# =============================================================================
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[0;33m
BLUE := \033[0;34m
NC := \033[0m

# =============================================================================
# 📋 HELP
# =============================================================================
.PHONY: help
help: ## Show this help message
	@echo -e "${BLUE}DataPilot Development Commands${NC}"
	@echo -e "${BLUE}==============================${NC}"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| sort \
		| awk 'BEGIN {FS=":.*?## "}; {printf "  ${GREEN}%-22s${NC} %s\n", $$1, $$2}'

# =============================================================================
# 🚀 SETUP & INSTALLATION
# =============================================================================
.PHONY: venv
venv: ## Create virtual environment
	@echo -e "${BLUE}Creating virtual environment...${NC}"
	$(PYTHON) -m venv .venv
	@echo -e "${GREEN}✓ Virtual environment created${NC}"
	@echo -e "${YELLOW}Activate:${NC}"
	@echo "  source .venv/bin/activate      # macOS/Linux"
	@echo "  .venv\\Scripts\\Activate.ps1   # Windows PowerShell"

.PHONY: install
install: ## Install production dependencies
	@echo -e "${BLUE}Installing production dependencies...${NC}"
	$(PIP) install -e .
	@echo -e "${GREEN}✓ Installed${NC}"

.PHONY: install-dev
install-dev: ## Install dev + GUI dependencies
	@echo -e "${BLUE}Installing dev dependencies (GUI enabled)...${NC}"
	$(PIP) install -e ".[dev,gui]"
	$(PRE_COMMIT) install
	@echo -e "${GREEN}✓ Dev dependencies installed${NC}"

.PHONY: install-minimal
install-minimal: ## Install dev deps without GUI
	@echo -e "${BLUE}Installing minimal dev dependencies...${NC}"
	$(PIP) install -e ".[dev]"
	@echo -e "${GREEN}✓ Installed${NC}"

.PHONY: upgrade
upgrade: ## Upgrade all dependencies
	@echo -e "${BLUE}Upgrading dependencies...${NC}"
	$(PIP) install --upgrade pip
	$(PIP) install --upgrade -e ".[dev,gui]"
	@echo -e "${GREEN}✓ Dependencies upgraded${NC}"

.PHONY: check-gui-deps
check-gui-deps: ## Verify GUI dependencies
	@$(PYTHON) - <<'EOF'
try:
    import pyqtgraph
    print("✓ pyqtgraph installed")
except Exception:
    print("✗ pyqtgraph missing")
    print("Run: pip install -e '.[gui]'")
    raise SystemExit(1)
EOF

# =============================================================================
# 🔧 DEVELOPMENT
# =============================================================================
.PHONY: format
format: ## Format code
	@echo -e "${BLUE}Formatting code...${NC}"
	$(BLACK) $(PACKAGE_NAME) $(TEST_DIR)
	$(ISORT) $(PACKAGE_NAME) $(TEST_DIR)
	@echo -e "${GREEN}✓ Formatting complete${NC}"

.PHONY: lint
lint: ## Lint code
	@echo -e "${BLUE}Linting code...${NC}"
	$(FLAKE8) $(PACKAGE_NAME) $(TEST_DIR)
	@echo -e "${GREEN}✓ Lint passed${NC}"

.PHONY: type-check
type-check: ## Run mypy
	@echo -e "${BLUE}Running type checks...${NC}"
	$(MYPY) $(PACKAGE_NAME)
	@echo -e "${GREEN}✓ Type checks passed${NC}"

.PHONY: check
check: lint type-check ## Run all quality checks
	@echo -e "${GREEN}✓ All checks passed${NC}"

.PHONY: fix
fix: format ## Auto-fix formatting
	@echo -e "${GREEN}✓ Fixes applied${NC}"

.PHONY: pre-commit
pre-commit: ## Run all pre-commit hooks
	@echo -e "${BLUE}Running pre-commit hooks...${NC}"
	$(PRE_COMMIT) run --all-files
	@echo -e "${GREEN}✓ Pre-commit passed${NC}"

# =============================================================================
# 🧪 TESTING
# =============================================================================
.PHONY: test
test: ## Run all tests
	@echo -e "${BLUE}Running tests...${NC}"
	$(PYTEST) $(TEST_DIR) -v $(PYTEST_OPTS)
	@echo -e "${GREEN}✓ Tests passed${NC}"

.PHONY: test-fast
test-fast: ## Fast test run
	$(PYTEST) $(TEST_DIR) -q

.PHONY: test-cov
test-cov: ## Tests with coverage
	@echo -e "${BLUE}Running tests with coverage...${NC}"
	$(PYTEST) $(TEST_DIR) -v $(PYTEST_OPTS) \
		--cov=$(PACKAGE_NAME) \
		--cov-report=term-missing \
		--cov-report=html \
		--cov-report=xml
	@echo -e "${GREEN}✓ Coverage generated${NC}"

.PHONY: test-gui
test-gui: check-gui-deps ## GUI stress tests
	@echo -e "${BLUE}Running GUI stress tests...${NC}"
	$(PYTEST) $(TEST_DIR)/test_gui_performance.py -v --run-stress
	@echo -e "${GREEN}✓ GUI tests passed${NC}"

# =============================================================================
# 📦 BUILD & DISTRIBUTION
# =============================================================================
.PHONY: build
build: clean ## Build package
	@echo -e "${BLUE}Building package...${NC}"
	$(PYTHON) -m build
	@echo -e "${GREEN}✓ Built in $(BUILD_DIR)/${NC}"

.PHONY: build-check
build-check: build ## Validate distribution
	$(TWINE) check $(BUILD_DIR)/*

.PHONY: publish-test
publish-test: build-check ## Publish to TestPyPI
	$(TWINE) upload --repository testpypi $(BUILD_DIR)/*

.PHONY: publish
publish: build-check ## Publish to PyPI
	$(TWINE) upload $(BUILD_DIR)/*

# =============================================================================
# 🧹 CLEANUP
# =============================================================================
.PHONY: clean
clean: ## Remove build artifacts
	rm -rf $(BUILD_DIR)/ *.egg-info/ .pytest_cache/ .mypy_cache/ \
	       .coverage htmlcov/ coverage.xml .benchmarks/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.py[co]" -delete
	@echo -e "${GREEN}✓ Cleaned${NC}"

.PHONY: clean-all
clean-all: clean ## Remove everything including venv
	rm -rf .venv/ .env .cache/
	@echo -e "${GREEN}✓ Everything removed${NC}"

# =============================================================================
# 🚀 RUN & VERIFY
# =============================================================================
.PHONY: run
run: ## Show CLI help
	$(PYTHON) -m datapilot.cli --help

.PHONY: run-gui
run-gui: check-gui-deps ## Launch GUI
	$(PYTHON) -m datapilot.gui

.PHONY: verify
verify: ## Verify installation
	$(PYTHON) --version
	$(PYTHON) -c "import datapilot; print(datapilot.__version__)"
	datapilot --version
	$(PYTEST) $(TEST_DIR)/test_cli.py::test_cli_help -x

# =============================================================================
# 🏁 SHORTCUTS
# =============================================================================
.PHONY: dev ci release release-test
dev: install-dev format check test
ci: check test-cov
release: clean check test-cov build publish
release-test: clean check test-cov build publish-test
