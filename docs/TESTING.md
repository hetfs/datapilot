# 🛠 Setup, Verification & Testing Guide

This guide covers **installation**, **verification**, and **testing workflows** for DataPilot.
Follow it end-to-end to ensure a reliable local setup and CI-ready contributions.

---

## 🚀 Quick Setup (Recommended)

Use the automated setup script to create a virtual environment, install dependencies, and run verification tests.

```bash
python scripts/datapilot_setup.py
```

This is the fastest and safest way to get started.

---

## 🔧 Manual Setup (Step-by-Step)

Use this method if you prefer full control over the environment.

```bash
# 1. Create a virtual environment
python -m venv .venv

# 2. Activate the environment

# Windows (Command Prompt)
.venv\Scripts\activate.bat

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# 3. Install DataPilot with all dev + GUI dependencies
# Includes PyQt6 and pyqtgraph (required for charts)
pip install -e ".[dev,gui]"

# 4. Run the full test suite
pytest tests/ -v
```

---

## ✅ Quick Verification

Confirm that both the CLI and GUI work correctly.

```bash
# CLI checks
datapilot --version
datapilot --help

# Generate sample data
datapilot generate-sample --rows 50

# Process the sample data
datapilot process sample_sales_data.csv output.xlsx --verbose

# Launch the GUI
python -m datapilot.gui
```

If charts are missing, ensure `pyqtgraph` is installed via the `gui` extras.

---

## ⚡ One-Liner Setup (Power Users)

```bash
# macOS/Linux
python -m venv .venv \
  && source .venv/bin/activate \
  && pip install -e ".[dev,gui]" \
  && pytest tests/ -v
```

```powershell
# Windows (PowerShell)
python -m venv .venv;
.\.venv\Scripts\Activate.ps1;
pip install -e ".[dev,gui]";
pytest tests\ -v
```

---

## 📋 Post-Setup Checklist

Confirm the following before continuing:

* ✅ Virtual environment is active
* ✅ Dependencies installed
  (`pip list | grep datapilot` or `pip list | findstr datapilot` on Windows)
* ✅ All tests pass
* ✅ CLI responds (`datapilot --help`)
* ✅ Sample data generated
* ✅ Processing produces output files
* ✅ GUI launches correctly (offscreen in headless environments)

---

## 🧪 Testing Guide

All tests use **pytest** and are grouped by markers.

### Run Tests

```bash
# Run all tests
pytest -v

# Unit tests only
pytest -v -m unit

# Integration tests (exclude stress)
pytest -v -m "not stress"

# Stress tests (large files, long-running)
pytest -v -m stress

# GUI tests (headless)
export QT_QPA_PLATFORM=offscreen
pytest -v -m gui

# Single test file
pytest -v tests/test_processor.py
```

Tip for development:

```bash
pytest -v --maxfail=1
```

---

## 🧠 Test Coverage Expectations

### Unit Tests

* Core logic (`IncrementalEngine`, cleaners, utils)
* No filesystem or GUI dependencies

### Integration Tests

* CLI workflows (`generate-sample`, `process`)
* GUI signal wiring and incremental updates
* Offscreen Qt execution

### Stress Tests

* Large CSV files
* Chunked incremental processing
* Memory-safe execution
* Correct cumulative metrics

---

## 🎨 GUI & Headless Testing

For CI or headless systems, configure Qt offscreen mode.

```bash
# Linux / macOS
export QT_QPA_PLATFORM=offscreen
```

```powershell
# Windows (PowerShell)
$env:QT_QPA_PLATFORM = "offscreen"
```

This is required for all PyQt6 GUI tests.

---

## 🔍 Linting & Type Checks

Run these before committing:

```bash
black --check src tests
isort --check-only src tests
mypy src
```

---

## 🪝 Pre-Commit Hooks

```bash
python -m pre_commit run --all-files
```

Ensure no hooks fail.

---

## 🧩 CI Readiness Checklist

Before opening a PR:

* [ ] All tests pass locally
* [ ] New features include tests
* [ ] GUI tests run headless
* [ ] Stress tests are tagged (`@pytest.mark.stress`)
* [ ] No linting or typing errors

---

## 🔧 Troubleshooting

```bash
# Upgrade core tooling
pip install --upgrade pip setuptools wheel

# Clear cache
pip cache purge

# Reinstall dependencies cleanly
pip install -e ".[dev,gui]" --no-cache-dir

# Verify Python version
python --version  # Python 3.10–3.14 supported
```

Verify installation:

```bash
python -c "import datapilot; print(f'DataPilot {datapilot.__version__} installed successfully')"
```
