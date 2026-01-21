# Supported Python Versions

This document defines the official Python version support policy for **DataPilot**.

Support is determined by a combination of:

- `pyproject.toml` (`requires-python`)
- Continuous Integration (CI) test matrix
- Upstream Python release lifecycle
- Dependency ecosystem readiness

This file is treated as **source-of-truth documentation**.

---

## ✅ Currently Supported Versions

| Python Version | Status    | Notes |
|---------------|-----------|-------|
| 3.10          | Supported | Minimum supported version |
| 3.11          | Supported | Fully tested in CI |
| 3.12          | Supported | Fully tested in CI |
| 3.13          | Supported | Supported once available on PyPI |
| 3.14          | Supported | Latest stable release |

All supported versions:

- Are compatible with all required dependencies
- Are allowed by `requires-python` in `pyproject.toml`
- Are expected to work without warnings or degraded functionality

---

## ❌ Unsupported Versions

| Python Version | Status        | Reason |
|---------------|---------------|--------|
| < 3.10        | Unsupported   | End-of-life or missing required features |
| 3.15+         | Unsupported   | Pre-release or unverified compatibility |

Python **3.15 and newer** are intentionally excluded until:

- Python is officially released
- Core dependencies confirm compatibility
- CI coverage is added

---

## CI Enforcement

DataPilot’s CI pipeline enforces Python compatibility by:

- Running tests on supported versions
- Failing builds on unsupported versions
- Preventing accidental support drift

If CI does not test a Python version, it is **not supported**, even if installation succeeds.

---

## Policy for Adding New Python Versions

A new Python version is considered supported only when **all** of the following are true:

1. Python version is officially released
2. Dependencies support the version
3. CI test matrix includes the version
4. `pyproject.toml` is updated
5. README badge is synchronized
6. This document is updated

Support is **never implied automatically**.

---

## Version Source References

- Python Release Cycle
  <https://peps.python.org/>

- PyPI Classifier Reference
  <https://pypi.org/classifiers/>

- Python Downloads
  <https://www.python.org/downloads/>

---

## Guarantees

- No silent support removal
- No undocumented version claims
- No pre-release guessing

If a Python version is not listed here, it is **not supported**.

---

**Maintained by CI. Enforced by policy.**

```

---

### 📍 Where to place it

```

SUPPORTED_PYTHON.md

```

Place it at the **repository root**, alongside:

```

README.md
pyproject.toml
LICENSE
