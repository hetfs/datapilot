<div align="center">

# 🚀 DataPilot Excel & CSV Automation

</div>

[![Python](https://img.shields.io/badge/python-3.10–3.14-blue)](https://www.python.org/)
[![PyPI](https://img.shields.io/pypi/v/datapilot)](https://pypi.org/project/datapilot/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000)](https://github.com/psf/black)
[![CI](https://github.com/hetfs/datapilot/actions/workflows/ci.yml/badge.svg)](https://github.com/hetfs/datapilot/actions/workflows/ci.yml)

[![Security](https://img.shields.io/badge/security-responsible-green.svg)](SECURITY.md)
[![Downloads](https://img.shields.io/pypi/dm/datapilot)](https://pypi.org/project/datapilot/)

**DataPilot is a local-first Python tool for cleaning, processing, and reporting Excel and CSV data.**
It provides a CLI, an optional GUI, and a clean internal API for automation, reproducibility, and batch workflows.

> Automate repetitive spreadsheet tasks with predictable, testable pipelines.

---

## Why DataPilot

| Capability          | DataPilot               | Manual Excel |
|---------------------|-------------------------|--------------|
| Duplicate handling  | Deterministic           | Error-prone  |
| Missing values      | Configurable strategies | Manual       |
| Batch processing    | Native                  | Slow         |
| Local execution     | Yes                     | Yes          |
| Automation friendly | Yes                     | No           |
| Version controlled  | Yes                     | No           |

---

## Key Features

### Data Cleaning

- Duplicate row removal
- Missing value strategies (mean, median, forward-fill, custom)
- Column filtering and normalization
- Date and text standardization
- Reproducible configurations

### Reporting

- Summary statistics
- Excel and CSV export
- Optional chart generation
- Validation before write

### Interfaces

- **CLI** for scripting and CI pipelines
- **GUI** for interactive workflows
- **Python API** for integration into existing systems

---

## Installation

### From PyPI

```bash
pip install datapilot
````

Optional GUI support:

```bash
pip install datapilot[gui]
```

Verify installation:

```bash
datapilot --version
```

---

## Quick Start

### CLI

```bash
datapilot process input.csv output.xlsx \
  --remove-duplicates \
  --fill-strategy median \
  --charts
```

### GUI

```bash
datapilot-gui
```

### Python API

```python
import pandas as pd
from datapilot.core.cleaner import DataCleaner

df = pd.read_csv("data.csv")

cleaner = DataCleaner(
    remove_duplicates=True,
    fill_strategy="mean",
)

cleaned = cleaner.process(df)
cleaned.to_excel("output.xlsx", index=False)
```

---

## Setup & Verification

### Quick Setup with Script (Recommended)

```bash
datapilot_setup.py
```

### Manual Setup

```bash
# Create virtual environment
python -m venv .venv

# Activate environment
# Windows (cmd)
.venv\Scripts\activate.bat
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

# Install dev & GUI dependencies
pip install -e ".[dev,gui]"

# Run tests
pytest tests/ -v
```

### One-Liner Setup (Power Users)

```bash
# macOS/Linux
python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev,gui]" && pytest tests/ -v

# Windows (PowerShell)
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -e ".[dev,gui]"; pytest tests/ -v
```

### Post-Setup Checklist

- ✅ Virtual environment activated
- ✅ Dependencies installed
- ✅ All tests pass
- ✅ CLI functional (`datapilot --help`)
- ✅ Sample data generated
- ✅ Processing works
- ✅ GUI launches correctly in offscreen mode if headless

---

## Running Tests

DataPilot tests are fully **cross-platform** and support GUI headless mode:

```bash
# Run all unit and integration tests
pytest -v --maxfail=1

# Run stress tests (engine-only large CSVs)
pytest -v -m stress

# Run GUI tests in offscreen mode
export QT_QPA_PLATFORM=offscreen  # Linux/macOS
$env:QT_QPA_PLATFORM = "offscreen" # Windows PowerShell
pytest -v tests/test_gui_interactive.py
```

::: **Tips:**
Use `@pytest.mark.unit` and `@pytest.mark.integration` to filter tests.
Stress tests are optional and tagged with `@pytest.mark.stress`.
GUI tests rely on offscreen mode for CI compatibility.
:::

[Check ful tests](./docs/TESTING.md)
---

## Configuration

DataPilot supports `.env` configuration:

```bash
cp .env.example .env
```

Adjust values as needed. All settings are optional with sensible defaults.

---

## CI & Development

- **CI validates:** package structure, formatting, types, tests, wheel build.
- **Development:**

```bash
git clone https://github.com/hetfs/datapilot.git
cd datapilot
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,gui]"
pytest
```

- **Formatting & linting:**

```bash
black .
isort .
mypy src
```

---

## Performance Notes

- Optimized for datasets up to several hundred MB
- Chunked processing for memory safety
- Fully local execution, zero telemetry
- GUI and CLI fully responsive for large CSVs

---

## Contributing

- Report bugs and request features via [Issues](https://github.com/hetfs/datapilot/issues)
- Submit PRs with passing tests and proper formatting
- Documentation contributions encouraged
- Maintain CI green

---

## License

MIT License – see [LICENSE](LICENSE)

---

## Citation

```bibtex
@software{datapilot2026,
  title  = {DataPilot: Excel and CSV Automation},
  author = {DataPilot Contributors},
  year   = {2026},
  url    = {https://github.com/hetfs/datapilot}
}
```

---

## Support

- Issues: [https://github.com/hetfs/datapilot/issues](https://github.com/hetfs/datapilot/issues)
- Discussions: [https://github.com/hetfs/datapilot/discussions](https://github.com/hetfs/datapilot/discussions)

---

<div align="center">

## DataPilot

**Clean data, predictable results, zero guesswork**

</div>

---

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=hetfs/datapilot\&type=date\&legend=top-left)](https://www.star-history.com/#hetfs/datapilot&type=date&legend=top-left)
