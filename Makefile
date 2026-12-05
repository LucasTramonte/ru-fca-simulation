.DEFAULT_GOAL := help
SHELL := /bin/sh
PYTHON ?= python
RUN := $(PYTHON) -I
IMAGE ?= ru-fca-analysis

.PHONY: help install install-dev pipeline dashboards lint test check docker-build docker-run docker-check clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "} {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	$(PYTHON) -m pip install -r requirements.txt

install-dev: ## Install runtime + development dependencies (pytest, ruff)
	$(PYTHON) -m pip install -r requirements-dev.txt

pipeline: ## Run the full data pipeline (needs the unpublished data folders)
	@test -f kitchen-production-planning/data/base/lunch.csv || { echo "The restaurant data is not published (see DATA_NOTICE.md). Place the data folders locally to run the pipeline."; exit 1; }
	cd kitchen-production-planning && $(RUN) scripts/01_extract_meals.py
	cd kitchen-production-planning && $(RUN) scripts/02_demand_takt.py
	cd kitchen-production-planning && $(RUN) scripts/03_planning_analysis.py
	cd kitchen-production-planning && $(RUN) scripts/04_report_figures.py
	cd kitchen-production-planning && $(RUN) scripts/05_measurement_analysis.py
	cd kitchen-production-planning && $(RUN) scripts/08_leftover_production.py
	cd kitchen-production-planning && $(RUN) scripts/09_products_machines.py
	cd kitchen-production-planning && $(RUN) scripts/10_leftover_statistics.py

dashboards: ## Redraw the English FlexSim dashboards and layout labels
	cd kitchen-production-planning/simulation-results && $(RUN) make_dashboards_en.py
	cd kitchen-production-planning/simulation-results && $(RUN) translate_layout_en.py

lint: ## Static checks (syntax errors and pyflakes) with ruff
	$(PYTHON) -m ruff check .

test: ## Run the data-integrity tests
	$(PYTHON) -m pytest -q

check: lint test ## Lint and test

docker-build: ## Build the Docker image
	docker build -t $(IMAGE) .

docker-run: ## Run the pipeline inside Docker (outputs land in the working tree)
	docker run --rm -v "$(CURDIR)/kitchen-production-planning/data:/app/kitchen-production-planning/data" -v "$(CURDIR)/kitchen-production-planning/figures:/app/kitchen-production-planning/figures" $(IMAGE)

docker-check: ## Run lint and tests inside Docker
	docker run --rm $(IMAGE) make check

clean: ## Remove caches
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache
