# 🔐 Security Policy

## Supported Versions

We actively maintain security updates for the following versions of **DataPilot**:

| Version | Supported |
|-------:|:---------:|
| 1.x    | ✅ Yes |
| < 1.0  | ❌ No |

Only the latest **minor and patch releases** of the current major version receive security fixes.
Users are strongly encouraged to upgrade promptly.

---

## Reporting a Vulnerability

If you discover a security vulnerability, **please report it responsibly**.

### 📩 How to Report

- **Email**: <hetfs0@gmail.com>
- **Subject**: `Security Vulnerability Report - DataPilot`
- **Include**:
  - A clear description of the issue
  - Steps to reproduce (if applicable)
  - Potential impact
  - Affected versions
  - Any proof-of-concept code (optional)

⚠️ **Do not open public GitHub issues for security vulnerabilities.**

---

## Response Timeline

We aim to follow this response process:

| Stage | Target Time |
|-----|-------------|
| Initial acknowledgment | ≤ 48 hours |
| Assessment & triage | ≤ 5 business days |
| Fix or mitigation | As soon as reasonably possible |
| Public disclosure | After fix is released |

Timelines may vary based on severity and complexity.

---

## Disclosure Policy

We follow **responsible disclosure** principles:

- Vulnerabilities are kept private until a fix is available
- Credit will be given to reporters unless anonymity is requested
- Coordinated disclosure is preferred

---

## Security Best Practices

DataPilot follows these security practices:

- Dependency vulnerability scanning
- Automated CI checks
- Minimal permissions and safe defaults
- No execution of untrusted input
- No network access without explicit user action

Users should also:

- Keep dependencies up to date
- Run DataPilot in isolated environments when handling sensitive data
- Avoid processing untrusted files without review

---

## Dependency Security

Dependencies are managed using:

- Explicit version constraints
- Regular update reviews
- Automated dependency monitoring

See [`DEPENDENCY_POLICY.md`](DEPENDENCY_POLICY.md) for details.

---

## Supported Platforms

Security guarantees apply only to officially supported platforms:

- Python **3.11 – 3.14**
- Windows, macOS, Linux

---

## Acknowledgements

We appreciate and acknowledge security researchers who help improve DataPilot’s safety.

Thank you for helping keep DataPilot secure 🤝
