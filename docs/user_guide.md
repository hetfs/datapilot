# DataPilot User Guide

Welcome to the comprehensive user guide for **DataPilot**! This guide helps you master every aspect of our Excel and CSV automation tool. Whether you’re a beginner or an advanced user, it covers installation, CLI, GUI, programmatic usage, testing, and best practices.

---

## 📋 Table of Contents

1. [Getting Started](#getting-started)
2. [Installation](#installation)
3. [Command Line Interface (CLI)](#command-line-interface-cli)
4. [Graphical Interface (GUI)](#graphical-interface-gui)
5. [Configuration & Settings](#configuration--settings)
6. [Advanced Features](#advanced-features)
7. [Testing & Validation](#testing--validation)
8. [Troubleshooting & Support](#troubleshooting--support)
9. [Best Practices](#best-practices)
10. [Examples & Tutorials](#examples--tutorials)

---

## 🚀 Getting Started

### Who This Guide Is For

* **Business Users** automating reports
* **Data Analysts** cleaning datasets
* **Developers** building pipelines
* **Researchers** standardizing experimental data
* **Administrators** streamlining routine tasks

### Prerequisites

* Basic spreadsheet knowledge
* Python 3.11–3.14 installed
* 500MB free disk space
* Internet access for installation

---

## 💻 Installation

### Quick Install

```bash
# Install DataPilot with GUI and CLI
pip install datapilot[gui]

# Verify installation
datapilot --version
````

### Development Installation (From Source)

```bash
# Clone repository
git clone https://github.com/hetfs/datapilot.git
cd datapilot

# Create virtual environment
python -m venv .venv

# Activate
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# Install development dependencies
pip install -e ".[dev,gui]"

# Run all tests to verify setup
pytest tests/ -v
```

### System Libraries for GUI (Linux)

```bash
sudo apt-get update
sudo apt-get install -y libegl1 libgl1 libxkbcommon-x11-0 libxcb-cursor0
```

### Post-Installation Checklist

* ✅ Verify Python 3.10–3.14
* ✅ Install required system libraries
* ✅ Activate virtual environment
* ✅ Test sample data

---

## 🖥️ Command Line Interface (CLI)

### Basic Commands

```bash
# Help and version
datapilot --help
datapilot process --help
datapilot --version

# Generate sample data
datapilot generate-sample --rows 500 --dataset-type sales

# Process a file
datapilot process sales.csv report.xlsx
```

### `process` Command Overview

```bash
datapilot process [OPTIONS] INPUT_FILE OUTPUT_FILE
```

**Key Options**

| Option                   | Description             | Default |
| ------------------------ | ----------------------- | ------- |
| `--remove-duplicates`    | Remove duplicate rows   | True    |
| `--fill-strategy`        | Missing values handling | literal |
| `--fill-value`           | Value for literal fill  | N/A     |
| `--remove-columns`       | Columns to exclude      | None    |
| `--summary/--no-summary` | Generate metrics        | True    |
| `--charts/--no-charts`   | Generate charts         | False   |
| `--verbose`              | Detailed output         | False   |

**Fill Strategies**

* `literal`: Replace missing with provided value
* `mean`, `median`, `mode`: Numeric calculations
* `forward`, `backward`: Propagate values

---

## 🎨 Graphical Interface (GUI)

* Launch GUI:

```bash
datapilot-gui
# or
python -m datapilot.gui
```

* Works headless for testing:

```bash
export QT_QPA_PLATFORM=offscreen
```

* Supports drag-and-drop, live previews, charts, and **incremental processing**.

**Workflow**

1. Load data (`.csv`, `.xlsx`)
2. Configure cleaning: duplicates, missing values, columns
3. Preview & validate transformations
4. Save results in Excel, CSV, or HTML

---

## 🚀 Advanced Features

* **Batch Processing**: Process multiple files with consistent configs
* **Custom Transformations**: Apply user-defined functions to datasets
* **API Usage**: Programmatic access via `DataCleaner`, `ReportGenerator`
* **Plugin System**: Extend functionality with reusable plugins

---

## 🧪 Testing & Validation

### How to Run Tests

```bash
# Run all tests
pytest -v

# Unit tests
pytest -v -m unit

# Integration tests (exclude stress)
pytest -v -m "not stress"

# GUI tests (headless)
export QT_QPA_PLATFORM=offscreen
pytest -v -m "gui"

# Stress tests for large files
pytest -v -m stress
```

### Test Categories

| Type        | Focus                                                  |
| ----------- | ------------------------------------------------------ |
| Unit        | Core logic (`DataCleaner`, utils, `IncrementalEngine`) |
| Integration | CLI/GUI workflow, incremental processing               |
| GUI         | Signals, table & chart updates in offscreen mode       |
| Stress      | Large CSV files, chunked memory-safe processing        |

---

## 📞 Support & Community

* Bug reports: [GitHub Issues](https://github.com/hetfs/datapilot/issues)
* Usage questions: [Discussions](https://github.com/hetfs/datapilot/discussions)
* Security advisories: [Security](https://github.com/hetfs/datapilot/security)

---

## 📄 License & Acknowledgments

* MIT License
* Built with ❤️ using pandas, PyQt6, Click

---

*Last updated: January 2026*
*DataPilot Version: 1.0.0*
*Documentation Version: 2.2*
