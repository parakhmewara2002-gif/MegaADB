# MegaADB V7 ULTRA PRO — developer Makefile
#
#   make help         show all targets
#   make run          launch the GUI
#   make test         run pytest
#   make lint         run ruff (errors only)
#   make compile      python -m py_compile every source file
#   make clean        remove build artifacts (dist/, build_temp/, caches)
#   make wheel        build sdist + wheel into dist/
#   make exe          PyInstaller onefile (.exe on Windows, ELF on Linux/mac)
#   make exe-dir      PyInstaller onedir (faster startup, multi-file)
#   make appimage     build a Linux AppImage (Linux only)
#   make dist-all     wheel + exe in one shot
#
# Phase 4 — Distribution.

PY      ?= python3
PIP     ?= $(PY) -m pip
NAME    ?= MegaADB_V7_K3AI_UGGAMER
MAIN    := MegaADB_V7_ULTRA_PRO.py

.PHONY: help run test lint compile clean wheel exe exe-dir appimage dist-all \
        deps deps-dev install-dev icons tab-icons

help:
	@echo "MegaADB V7 ULTRA PRO — developer targets"
	@echo ""
	@awk -F':.*##' '/^[a-zA-Z_-]+:.*##/ {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

run: ## launch the GUI
	$(PY) $(MAIN)

test: ## run pytest
	$(PY) -m pytest tests/ -v --tb=short

lint: ## run ruff (errors only, matches CI)
	ruff check --select E9,F4,F6,F821,F901 src/ tests/ $(MAIN)

compile: ## python -m py_compile every source file (fast syntax check)
	$(PY) -m py_compile $(MAIN)
	$(PY) -m compileall -q src/megaadb/
	@echo "  [OK] all sources compile clean"

deps: ## install runtime dependencies
	$(PIP) install -r requirements.txt

deps-dev: ## install developer extras (pyinstaller, pytest, ruff, ...)
	$(PIP) install -e ".[dev]"

install-dev: deps-dev ## alias for deps-dev

clean: ## remove build artifacts + caches
	rm -rf build_temp/ dist/ *.egg-info/ src/*.egg-info/
	rm -rf .pytest_cache/ .ruff_cache/ .mypy_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name '*.pyc' -delete
	@echo "  [OK] cleaned"

wheel: ## build sdist + wheel into dist/
	$(PIP) install --upgrade build
	$(PY) -m build
	@ls -la dist/

icons: ## (re)generate logo PNG/.ico/.icns from scripts/build_icons.py
	$(PY) scripts/build_icons.py

tab-icons: ## (re)generate the 20 notebook tab category PNGs
	$(PY) scripts/build_tab_icons.py

exe: ## PyInstaller onefile (.exe on Windows, ELF on Linux/mac)
	$(PY) build_helper.py $(NAME)

exe-dir: ## PyInstaller onedir (faster startup, multi-file)
	$(PY) build_helper.py $(NAME) --onedir

appimage: ## build a Linux AppImage (Linux only)
	@bash scripts/build_appimage.sh "$(NAME)"

dist-all: wheel exe ## wheel + exe in one shot
	@echo "  [OK] dist-all artifacts ready in dist/"
