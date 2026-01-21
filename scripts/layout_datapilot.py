#!/usr/bin/env python3
"""
layout_datapilot.py - Verify or fix DataPilot package structure.

Usage:
    python layout_datapilot.py        # Fix/create missing files
    python layout_datapilot.py --check  # Check only, fail if missing (CI-friendly)
"""

import argparse
import sys
from pathlib import Path

# =============================================================================
# Constants
# =============================================================================

BASE_DIR = Path(__file__).parent.parent.resolve()

# ---------------------------------------------------------------------------
# Files required for DataPilot package
# ---------------------------------------------------------------------------

FILES_TO_CREATE = {
    "src/datapilot/__init__.py": '''"""
DataPilot - Professional Excel/CSV Automation Tool.
"""

__version__ = "1.0.0"
__author__ = "DataPilot Team"

from datapilot.core.cleaner import DataCleaner, CleaningConfig, FillStrategy
from datapilot.core.processor import DataProcessor
from datapilot.core.reporter import ReportGenerator

__all__ = [
    "DataCleaner",
    "CleaningConfig",
    "FillStrategy",
    "DataProcessor",
    "ReportGenerator",
]
''',
    "src/datapilot/__main__.py": '''"""
Main entry point for DataPilot.
"""

import sys
from datapilot.cli import main

if __name__ == "__main__":
    sys.exit(main())
''',
    "src/datapilot/core/__init__.py": '''"""
Core functionality for DataPilot.
"""

from datapilot.core.cleaner import DataCleaner, CleaningConfig, FillStrategy
from datapilot.core.processor import DataProcessor
from datapilot.core.reporter import ReportGenerator
from datapilot.core.utils import generate_sample_data

__all__ = [
    "DataCleaner",
    "CleaningConfig",
    "FillStrategy",
    "DataProcessor",
    "ReportGenerator",
    "generate_sample_data",
]
''',
    "src/datapilot/models/__init__.py": '''"""
Data models for DataPilot.
"""

from datapilot.models.config import AppConfig, ProcessingConfig, OutputConfig

__all__ = ["AppConfig", "ProcessingConfig", "OutputConfig"]
''',
    "src/datapilot/ui/__init__.py": '''"""
UI components for DataPilot.
"""

__all__ = []
''',
    "tests/__init__.py": '''"""
Test suite for DataPilot.
"""
''',
    "tests/test_core/__init__.py": '''"""
Tests for core functionality.
"""
''',
}

# ---------------------------------------------------------------------------
# Default .gitignore content
# ---------------------------------------------------------------------------

GITIGNORE_CONTENT = """# Python
__pycache__/
*.py[cod]
*.so
.Python
build/
dist/
*.egg-info/

# Virtual Environment
.venv/
venv/
env/

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Data files
*.xlsx
*.csv
*.log
"""

# =============================================================================
# Helper Functions
# =============================================================================


def print_status(symbol: str, message: str) -> None:
    """Print status messages in a consistent format."""
    print(f"  {symbol} {message}")


def create_or_check_files(check_mode: bool = False) -> int:
    """
    Check or create required files for DataPilot package.

    Args:
        check_mode: If True, only checks files without creating them.

    Returns:
        Number of missing files.
    """
    missing_count = 0

    for rel_path, content in FILES_TO_CREATE.items():
        path = BASE_DIR / Path(rel_path)
        if not path.exists():
            missing_count += 1
            if check_mode:
                print_status("⚠️", f"Missing: {rel_path}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                print_status("✓", f"Created: {rel_path}")
        else:
            print_status("✓", f"Exists: {rel_path}")

    # Check or create .gitignore
    gitignore_path = BASE_DIR / ".gitignore"
    if not gitignore_path.exists():
        missing_count += 1
        if check_mode:
            print_status("⚠️", ".gitignore missing")
        else:
            gitignore_path.write_text(GITIGNORE_CONTENT, encoding="utf-8")
            print_status("✓", "Created: .gitignore")
    else:
        print_status("✓", ".gitignore exists")

    return missing_count


# =============================================================================
# Main
# =============================================================================


def main() -> None:
    """CLI entry point for fixing or checking package structure."""
    parser = argparse.ArgumentParser(
        description="Fix or check DataPilot package structure."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check structure only, do not create files (CI-friendly)",
    )
    args = parser.parse_args()

    mode_str = "Check mode" if args.check else "Fix mode"
    print(f"\n⚙️  {mode_str} - verifying package structure...\n")

    missing_count = create_or_check_files(check_mode=args.check)

    if args.check:
        if missing_count > 0:
            print(f"\n❌ {missing_count} file(s) are missing! CI check failed.")
            sys.exit(1)
        else:
            print("\n✅ All files exist. CI check passed! 🎉")
            sys.exit(0)
    else:
        print(f"\n✅ Package structure verified. {missing_count} file(s) created.\n")


if __name__ == "__main__":
    main()
