# 📊 DataPilot Documentation

Welcome to **DataPilot**, an all-in-one automation toolkit for Excel and CSV data processing.
DataPilot turns messy spreadsheets into clean, actionable reports using a fast CLI, a friendly GUI, and a robust processing engine built for reliability.

---

## 📚 Table of Contents

### Getting Started

* [Quick Start](#-quick-start)
* [Installation & Setup](#-installation--setup)
* [Verification](#-verification)

### User Guides

* [Command Line Interface](#-command-line-interface)
* [Graphical Interface](#-graphical-interface)
* [Configuration](#-configuration)
* [Testing & CI](#-testing--ci)

### Reference

* [Architecture](#-architecture-overview)
* [Feature Reference](#-feature-reference)
* [API Documentation](api/)

---

## ✨ Why DataPilot

DataPilot bridges the gap between manual spreadsheet work and fully automated pipelines.

It is designed for:

* Analysts automating recurring Excel reports
* Researchers cleaning and validating datasets
* Developers building repeatable data workflows
* Teams that want local, privacy-first processing

---

## 🚀 Quick Start

Install DataPilot with GUI support and process your first file.

```bash
pip install datapilot[gui]

datapilot process messy_data.csv clean_report.xlsx --remove-duplicates --charts
```

Launch the graphical interface:

```bash
datapilot-gui
```

### Key Features

* 🧹 Smart data cleaning
* 📊 Professional Excel reports with charts
* 🤖 CLI and GUI workflows
* ⚡ Incremental, memory-safe processing
* 🔒 100% local execution

---

## 🛠 Installation & Setup

### Recommended Automated Setup

Use the setup script to create a virtual environment, install dependencies, and run verification tests.

```bash
python scripts/datapilot_setup.py
```

This is the fastest and safest way to get started.

---

### Manual Setup

For full control over the environment:

```bash
# Create virtual environment
python -m venv .venv

# Activate it
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# Install with dev and GUI dependencies
pip install -e ".[dev,gui]"
```

---

## ✅ Verification

Confirm that both CLI and GUI work correctly.

```bash
# CLI checks
datapilot --version
datapilot --help

# Generate sample data
datapilot generate-sample --rows 50

# Process sample data
datapilot process sample_sales_data.csv output.xlsx --verbose

# Launch GUI
python -m datapilot.gui
```

If charts are enabled, ensure `pyqtgraph` is installed via the GUI extras.

---

## 🧠 One-Liner Setup

### macOS / Linux

```bash
python -m venv .venv \
  && source .venv/bin/activate \
  && pip install -e ".[dev,gui]" \
  && pytest -v
```

### Windows (PowerShell)

```powershell
python -m venv .venv;
.\.venv\Scripts\Activate.ps1;
pip install -e ".[dev,gui]";
pytest -v
```

---

## 🧪 Testing & CI

DataPilot uses **pytest** with clear markers for test categories.

### Run Tests

```bash
# All tests
pytest -v

# Unit tests only
pytest -v -m unit

# Integration tests
pytest -v -m "not stress"

# Stress tests
pytest -v -m stress

# GUI tests (headless)
export QT_QPA_PLATFORM=offscreen
pytest -v -m gui
```

Tip for development:

```bash
pytest -v --maxfail=1
```

---

### Linting & Type Checks

```bash
black --check src tests
isort --check-only src tests
mypy src
```

---

### Pre-Commit Hooks

```bash
python -m pre_commit run --all-files
```

---

### CI Requirements

* All tests pass locally before push
* GUI tests run headless (`QT_QPA_PLATFORM=offscreen`)
* Stress tests are tagged and run selectively
* No formatting or typing errors

---

## 🏗 Architecture Overview

```
Core
├── Cleaning Engine (pandas transformations)
├── Incremental Processor (chunked execution)
├── Reporting Engine (stats, charts, exports)
└── Configuration System

Interfaces
├── CLI (Click)
├── GUI (PyQt6)
└── Python API
```

---

## 📌 Feature Reference

### Data Cleaning

* Duplicate removal
* Missing value handling
* Column reordering and renaming
* Date normalization
* Text standardization

### Reporting

* Summary statistics
* Excel charts
* Multi-format export
* GUI previews

### User Experience

* Scriptable CLI
* Visual GUI
* Progress tracking
* Clear error recovery

---

## 🎯 Supported Platforms

* Windows 10/11
* macOS 10.15+
* Linux (Ubuntu, Fedora)
* Docker

**Recommended**

* Python 3.11+
* 8GB RAM
* SSD storage

---

## 🤝 Community & Support

* Documentation: [https://docs.datapilot.dev](https://docs.datapilot.dev)
* Issues: [https://github.com/hetfs/datapilot/issues](https://github.com/hetfs/datapilot/issues)
* Discussions: [https://github.com/hetfs/datapilot/discussions](https://github.com/hetfs/datapilot/discussions)
* Email: [support@datapilot.dev](mailto:support@datapilot.dev)

Contributing:

* Contribution [Guide](./CONTRIBUTING.md)

---

## 📄 License

* MIT [License](../LICENSE)
* Local processing by default
* Trademarks: DataPilot™, Excel®

---

**Ready to automate your data workflows?**
Start with the [Quick Start](#-quick-start) or explore the examples.

*DataPilot. Clean data. Smart reports. Zero friction.*
