# Dependency Management Policy

## Project: DataPilot

This document defines how DataPilot manages dependencies to ensure stability,
security, reproducibility, and predictable releases.

It applies to **runtime**, **optional**, **testing**, and **development**
dependencies.

---

## Goals

- Prevent accidental breaking changes from upstream libraries
- Maintain long-term compatibility across supported Python versions
- Ensure reproducible builds and reliable CI results
- Balance stability with timely security and bug fixes

---

## Supported Python Versions

DataPilot officially supports:

- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13
- Python 3.14

Support is defined by:

- Passing CI
- Passing all unit, integration, and GUI tests
- Successful packaging and installation

---

## Dependency Categories

### 1. Core Runtime Dependencies

Defined in `[project.dependencies]` inside `pyproject.toml`.

Examples:

- pandas
- numpy
- click
- matplotlib

**Policy**

- Always specify **both lower and upper bounds**
- Upper bounds prevent silent major-version breakage
- Runtime dependencies must support all official Python versions

Example:

```toml
pandas>=2.0,<3.0
````

---

### 2. Optional Dependencies (Extras)

Defined under `[project.optional-dependencies]`.

Examples:

- `gui` (PyQt6)
- `test` (pytest, pytest-qt)
- `dev` (black, mypy, twine)

**Policy**

- Extras must be optional and never imported at runtime by default
- GUI extras must degrade gracefully when not installed
- Extras may evolve faster than core dependencies

---

### 3. Development Dependencies

Included in the `dev` extra.

**Policy**

- Used only for development, linting, packaging, and CI
- Must not be required to run DataPilot
- May update more aggressively than runtime dependencies

---

## Version Pinning Strategy

| Dependency Type | Lower Bound | Upper Bound |
| --------------- | ----------- | ----------- |
| Runtime         | Required    | Required    |
| Optional        | Required    | Required    |
| Development     | Required    | Required    |

### Why upper bounds matter

- Prevents surprise breakages in CI
- Makes releases reproducible
- Simplifies debugging and support

---

## Updating Dependencies

### Allowed Updates

- Minor versions: allowed anytime
- Patch versions: allowed anytime
- Major versions: **require review and release note**

### Update Workflow

1. Update dependency bounds in `pyproject.toml`
2. Run full test suite:

   ```bash
   pytest
   ```

3. Build and validate:

   ```bash
   python -m build
   twine check dist/*
   ```

4. Document changes in the release notes

---

## Dependency Review Checklist

Before merging dependency updates:

- [ ] All tests pass
- [ ] CLI works without optional extras
- [ ] GUI still launches when `gui` extra is installed
- [ ] No new warnings introduced
- [ ] Packaging passes `twine check`
- [ ] Python version compatibility verified

---

## Security Updates

- Security patches may bypass normal release cadence
- Critical vulnerabilities should be patched immediately
- CVE-related changes must be documented in the changelog

---

## Dependency Automation

DataPilot uses dependency automation tools where possible.

### Recommended Tools

- Dependabot (GitHub)
- Renovate (optional)

**Policy**

- Automated PRs must run full CI
- Major upgrades require manual review
- Automation should never auto-merge major version changes

---

## Deprecated Dependencies

- Deprecated dependencies must be announced
- Removal requires:

  - One minor release notice
  - Clear migration guidance

---

## Reproducibility Guarantees

DataPilot guarantees that:

- Released versions can be rebuilt from source
- Dependency constraints prevent accidental drift
- CI and local builds use identical dependency rules

---

## Questions or Changes

Changes to this policy require:

- Maintainer approval
- Documentation update
- CI validation

---

## Summary

This policy ensures DataPilot remains:

- Stable
- Secure
- Predictable
- Contributor-friendly

It is a living document and may evolve with the project.
