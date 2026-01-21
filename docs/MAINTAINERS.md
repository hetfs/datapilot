# MAINTAINERS

This document defines the **maintainers**, their **responsibilities**, and the **decision-making process** for the DataPilot project.

Its purpose is to ensure long-term sustainability, clarity, and trust for contributors and users.

---

## Project Overview

**DataPilot** is a local-first Excel and CSV automation tool focused on:

* Data cleaning and processing
* Reporting and visualization
* CLI and optional GUI workflows
* Stability, reproducibility, and maintainability

The project follows modern Python standards (PEP 517, PEP 621, strict testing, and CI-driven releases).

---

## Current Maintainers

### Core Maintainer

| Name    | Role            | GitHub | Contact                                       |
| ------- | --------------- | ------ | --------------------------------------------- |
| Fredaws | Lead Maintainer | @hetfs | [hetfs01@gmail.com](mailto:hetfs01@gmail.com) |

The Lead Maintainer has final authority over:

* Releases and versioning
* Architectural decisions
* Security disclosures and fixes
* Dependency update approvals

---

## Maintainer Responsibilities

Maintainers are responsible for ensuring that DataPilot remains:

### Code Quality

* Enforce formatting, linting, and typing standards
* Ensure new code includes tests where applicable
* Reject changes that reduce clarity or stability

### Releases

* Review and approve release pull requests
* Ensure `twine check` passes before publishing
* Validate changelogs and version bumps
* Trigger and monitor GitHub release workflows

### Dependencies

* Follow the rules defined in `DEPENDENCY_POLICY.md`
* Review dependency updates for risk and impact
* Avoid unbounded dependency upgrades

### Security

* Handle vulnerability reports per `SECURITY.md`
* Coordinate responsible disclosure
* Issue patched releases when required

### Community

* Review pull requests in a timely manner
* Provide clear, respectful feedback
* Guide contributors toward project standards

---

## Decision-Making Process

DataPilot uses a **consensus-first** approach:

1. Discussion in GitHub issues or pull requests
2. Maintainer review and feedback
3. Consensus when possible
4. Final decision by the Lead Maintainer if needed

Breaking changes **must** be:

* Clearly documented
* Versioned correctly
* Justified with technical reasoning

---

## Adding New Maintainers

New maintainers may be added when they demonstrate:

* Consistent, high-quality contributions
* Good understanding of the project architecture
* Respectful collaboration and communication
* Willingness to uphold project standards

### Process

1. Nomination by an existing maintainer
2. Discussion in a GitHub issue or PR
3. Approval by the Lead Maintainer
4. Update to this document

---

## Removing Maintainers

A maintainer may step down voluntarily or be removed if they:

* Are inactive for an extended period
* Violate the Code of Conduct
* Compromise project security or integrity

Removal decisions are documented and handled respectfully.

---

## Scope of Authority

Maintainers **may not**:

* Publish releases without CI passing
* Ignore security reports
* Merge changes that bypass documented policies

Maintainers **are encouraged** to:

* Improve documentation proactively
* Reduce complexity where possible
* Automate repetitive tasks

---

## Contact

For maintainer-related concerns:

* Open a GitHub issue
* Or contact the Lead Maintainer directly

Security issues **must not** be reported publicly.
Follow the instructions in `SECURITY.md`.

---

## Document History

* Initial version created for DataPilot v1.0.0
