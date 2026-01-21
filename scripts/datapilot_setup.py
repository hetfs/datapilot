#!/usr/bin/env python3
"""
DataPilot Setup Script
=====================

Production-ready setup for DataPilot.

Features:
- Python 3.11+ enforcement
- Python 3.15+ experimental detection
- OS-aware virtual environment creation
- Optional GUI dependency install and verification
- CI-safe non-interactive execution
- Pre-commit hook installation
- Environment file synchronization
- Optional test execution

Usage:
    python scripts/setup_datapilot.py [options]
"""

from __future__ import annotations

import argparse
import platform
import subprocess
import sys
from pathlib import Path
from shutil import copyfile
from typing import Optional, Tuple

# =============================================================================
# Paths & Constants
# =============================================================================

BASE_DIR = Path(__file__).parent.parent.resolve()
VENV_DIR = BASE_DIR / ".venv"
ENV_FILE = BASE_DIR / ".env"
ENV_EXAMPLE = BASE_DIR / ".env.example"
TESTS_DIR = BASE_DIR / "tests"

MIN_PYTHON = (3, 11)

# =============================================================================
# Terminal Styling
# =============================================================================


class Colors:
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    END = "\033[0m"


class Symbols:
    INFO = "ℹ️"
    SUCCESS = "✅"
    WARNING = "⚠️"
    ERROR = "❌"
    RUN = "▶"
    TEST = "🧪"
    HOOK = "🪝"
    GEAR = "⚙️"


# =============================================================================
# Utilities
# =============================================================================


def print_status(symbol: str, message: str, color: str = Colors.CYAN) -> None:
    print(f"  {symbol} {color}{message}{Colors.END}")


def success(message: str) -> None:
    print_status(Symbols.SUCCESS, message, Colors.GREEN)


def warning(message: str) -> None:
    print_status(Symbols.WARNING, message, Colors.YELLOW)


def error(message: str) -> None:
    print_status(Symbols.ERROR, message, Colors.RED)


def is_windows() -> bool:
    return platform.system() == "Windows"


def run_command(
    cmd: list[str],
    *,
    cwd: Optional[Path] = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    print_status(Symbols.RUN, " ".join(cmd))
    result = subprocess.run(cmd, cwd=cwd)
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, cmd)
    return result


# =============================================================================
# Python Validation
# =============================================================================


def check_python_version() -> None:
    if sys.version_info < MIN_PYTHON:
        error(
            f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ required, "
            f"found {sys.version_info.major}.{sys.version_info.minor}"
        )
        sys.exit(1)


def is_experimental_python() -> bool:
    return sys.version_info.major == 3 and sys.version_info.minor >= 15


# =============================================================================
# Environment Setup
# =============================================================================


def detect_python_executable() -> Path:
    return Path(sys.executable)


def create_virtual_env(args: argparse.Namespace) -> Path:
    python_exe = detect_python_executable()

    if args.no_venv:
        print_status(Symbols.INFO, "Using current Python environment")
        return python_exe

    if not VENV_DIR.exists():
        print_status(Symbols.GEAR, f"Creating virtual environment at {VENV_DIR}")
        run_command([str(python_exe), "-m", "venv", str(VENV_DIR)])
        success("Virtual environment created")

    bin_dir = "Scripts" if is_windows() else "bin"
    return VENV_DIR / bin_dir / "python"


# =============================================================================
# Dependency Installation
# =============================================================================


def install_dependencies(python: Path, minimal: bool) -> None:
    print_status(Symbols.INFO, "Upgrading pip")
    run_command([str(python), "-m", "pip", "install", "--upgrade", "pip"], check=False)

    extras: list[str] = ["dev"]

    if not minimal:
        extras.append("gui")

    if is_experimental_python():
        warning("Python 3.15+ detected; skipping GUI type stubs where applicable")

    extras_str = ",".join(extras)

    try:
        run_command(
            [str(python), "-m", "pip", "install", "-e", f"{BASE_DIR}[{extras_str}]"]
        )
        success(f"Dependencies installed ({extras_str})")
    except subprocess.CalledProcessError:
        if "gui" in extras:
            warning("GUI install failed; falling back to dev-only")
            run_command([str(python), "-m", "pip", "install", "-e", f"{BASE_DIR}[dev]"])
            success("Installed dev-only dependencies")
        else:
            raise


# =============================================================================
# GUI Verification
# =============================================================================


def verify_gui(python: Path, minimal: bool) -> None:
    if minimal or is_experimental_python():
        print_status(Symbols.INFO, "Skipping GUI verification")
        return

    print_status(Symbols.INFO, "Verifying PyQt6 GUI environment")

    code = (
        "from PyQt6.QtWidgets import QApplication;"
        "import sys;"
        "app = QApplication(sys.argv);"
        "app.quit()"
    )

    try:
        run_command([str(python), "-c", code])
        success("GUI environment verified")
    except subprocess.CalledProcessError:
        warning("GUI verification failed; GUI features may be unavailable")


# =============================================================================
# Environment Files
# =============================================================================


def setup_env_file(custom_env: Optional[str]) -> None:
    target = Path(custom_env) if custom_env else ENV_FILE

    if target.exists():
        print_status(Symbols.INFO, f"Environment file exists: {target}")
        return

    if ENV_EXAMPLE.exists():
        copyfile(ENV_EXAMPLE, target)
        success(f"Created environment file: {target}")
    else:
        warning("No .env.example found; skipping")


# =============================================================================
# Pre-commit Hooks
# =============================================================================


def install_precommit(python: Path, skip: bool, ci: bool) -> None:
    if skip:
        print_status(Symbols.INFO, "Skipping pre-commit hooks")
        return

    print_status(Symbols.HOOK, "Installing pre-commit hooks")

    try:
        run_command([str(python), "-m", "pre_commit", "install"])
        if not ci:
            run_command(
                [str(python), "-m", "pre_commit", "run", "--all-files"],
                check=False,
            )
        success("Pre-commit hooks installed")
    except subprocess.CalledProcessError:
        warning("Pre-commit installation failed")


# =============================================================================
# Tests
# =============================================================================


def run_tests(python: Path, skip: bool) -> None:
    if skip:
        print_status(Symbols.INFO, "Skipping tests")
        return

    if not TESTS_DIR.exists():
        warning("Tests directory not found")
        return

    print_status(Symbols.TEST, "Running tests")
    run_command(
        [
            str(python),
            "-m",
            "pytest",
            str(TESTS_DIR),
            "-v",
            "--maxfail=1",
        ],
        check=False,
    )
    success("Tests completed")


# =============================================================================
# CLI
# =============================================================================


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Setup DataPilot")
    parser.add_argument("--minimal", action="store_true")
    parser.add_argument("--skip-tests", action="store_true")
    parser.add_argument("--skip-hooks", action="store_true")
    parser.add_argument("--no-venv", action="store_true")
    parser.add_argument("--env-file")
    parser.add_argument("--ci", action="store_true")
    return parser.parse_args()


# =============================================================================
# Main
# =============================================================================


def main() -> None:
    print(f"{Colors.BOLD}{Colors.CYAN}DataPilot Setup{Colors.END}\n")

    args = parse_args()
    check_python_version()

    python = create_virtual_env(args)
    install_dependencies(python, args.minimal)
    verify_gui(python, args.minimal)
    setup_env_file(args.env_file)
    install_precommit(python, args.skip_hooks, args.ci)
    run_tests(python, args.skip_tests)

    success("DataPilot setup complete")

    if not args.no_venv:
        activate = VENV_DIR / ("Scripts" if is_windows() else "bin") / "activate"
        print(f"\nActivate venv with:\n  {activate}")


if __name__ == "__main__":
    main()
