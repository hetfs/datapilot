# Contributing to DataPilot

Thank you for your interest in contributing to **DataPilot** 🎉
Community contributions help keep the project reliable, secure, and useful.

This guide explains **how to contribute effectively**, from reporting bugs to submitting pull requests.

---

## Code of Conduct

By participating in this project, you agree to follow respectful and professional behavior.

* Be kind and constructive
* Assume good intent
* Respect different viewpoints
* Avoid personal attacks or harassment

Serious violations may result in removal from the project.

---

## Ways to Contribute

You can contribute by:

* Reporting bugs
* Suggesting features or improvements
* Improving documentation
* Fixing issues or implementing new features
* Improving test coverage
* Reviewing pull requests

---

## Reporting Bugs

Before opening a new issue:

1. Search existing issues to avoid duplicates
2. Confirm the bug occurs on the latest version
3. Try to reproduce the issue with a minimal example

### Bug Report Checklist

Include:

* Operating system and Python version
* DataPilot version
* Exact command or code used
* Expected vs actual behavior
* Tracebacks or error messages
* Sample input files (if safe to share)

---

## Feature Requests

Feature requests are welcome if they:

* Solve a real problem
* Fit DataPilot’s scope (local-first data automation)
* Avoid unnecessary complexity

Please include:

* Use case description
* Proposed CLI or API design
* Alternatives considered

---

## Development Setup

### Prerequisites

* Python **3.11–3.14**
* Git
* A virtual environment tool

### Clone the Repository

```bash
git clone https://github.com/hetfs/datapilot.git
cd datapilot
```

### Create a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
```

### Install Development Dependencies

```bash
pip install -e .[dev]
```

---

## Running Tests

DataPilot uses **pytest** with strict marker enforcement.

### Run All Tests

```bash
pytest
```

### Run Only Unit Tests

```bash
pytest -m unit
```

### Run Integration Tests

```bash
pytest -m integration
```

### Run GUI Tests

```bash
pytest -m gui
```

GUI tests require:

* PyQt6
* A graphical environment (or Xvfb on Linux CI)

---

## Code Style

### Formatting

* **Black** is required
* **isort** is used for imports

```bash
black src tests
isort src tests
```

### Linting

* flake8
* mypy (strict)

```bash
flake8 src
mypy src
```

---

## Writing Tests

All new features and bug fixes **must include tests**.

### Test Guidelines

* Use descriptive test names
* Prefer unit tests when possible
* Mark tests correctly:

  * `@pytest.mark.unit`
  * `@pytest.mark.integration`
  * `@pytest.mark.gui`
  * `@pytest.mark.performance`
  * `@pytest.mark.stress`

Tests without markers may be rejected.

---

## Pull Request Process

### Before Submitting

Ensure:

* Tests pass locally
* Code is formatted
* No new warnings or errors
* Documentation is updated if needed

### Pull Request Checklist

* Clear title and description
* Linked issue (if applicable)
* Tests added or updated
* No unrelated changes

### Review Process

1. Automated checks must pass
2. Maintainer review and feedback
3. Revisions if needed
4. Merge by a maintainer

---

## Commit Messages

Use clear, meaningful commit messages:

```text
feat: add CSV chunked processing
fix: handle empty Excel sheets gracefully
docs: update CLI usage examples
test: improve processor coverage
```

---

## Versioning

DataPilot follows **Semantic Versioning**:

* **MAJOR**: Breaking changes
* **MINOR**: New features
* **PATCH**: Bug fixes

Do not bump versions manually unless requested.

---

## Security Issues

Do **not** report security issues publicly.

Follow the instructions in `SECURITY.md`.

---

## Dependency Changes

Dependency updates must comply with `DEPENDENCY_POLICY.md`.

Avoid introducing:

* Unbounded dependencies
* Heavy dependencies without justification

---

## License

By contributing, you agree that your contributions are licensed under the **MIT License**.

---

## Getting Help

If you need help:

* Open a GitHub issue
* Ask for clarification in a pull request

Maintainers are happy to help when guidelines are followed.

---

Thank you for contributing to **DataPilot** 🚀
