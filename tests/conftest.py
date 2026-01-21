# tests/conftest.py

"""
Shared pytest fixtures for DataPilot tests.

Used by:
- Core engine tests
- CLI tests
- GUI and performance tests
"""

from __future__ import annotations

import os
from typing import Callable

import pandas as pd
import pytest

# ---------------------------------------------------------------------------
# Pytest CLI Options
# ---------------------------------------------------------------------------


def pytest_addoption(parser):
    """
    Register custom CLI options.
    """
    parser.addoption(
        "--run-stress",
        action="store_true",
        default=False,
        help="Run stress tests (large files, performance tests, etc.)",
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _require_generate_sample_data() -> Callable[..., pd.DataFrame]:
    """
    Lazily import generate_sample_data.

    Skip tests gracefully if unavailable.
    """
    try:
        from datapilot.core.utils import generate_sample_data
    except Exception as exc:  # noqa: BLE001
        pytest.skip(
            f"generate_sample_data unavailable: {exc}", allow_module_level=False
        )
    return generate_sample_data


# ---------------------------------------------------------------------------
# Core Data Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """Small in-memory DataFrame for unit tests."""
    return pd.DataFrame(
        {
            "Name": ["Alice", "Bob", "Bob"],
            "Value": [1, None, 3],
        }
    )


@pytest.fixture
def sales_df() -> pd.DataFrame:
    """Medium sales dataset for processing tests."""
    generate_sample_data = _require_generate_sample_data()
    return generate_sample_data(1_000, "sales")


@pytest.fixture
def large_sales_df(request) -> pd.DataFrame:
    """
    Large dataset for stress and performance tests.

    Enabled only with --run-stress.
    """
    if not request.config.getoption("--run-stress", default=False):
        pytest.skip("Stress tests not enabled. Use --run-stress.")
    generate_sample_data = _require_generate_sample_data()
    return generate_sample_data(500_000, "sales")


# ---------------------------------------------------------------------------
# File-Based Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def csv_file(tmp_path, sales_df) -> str:
    """Temporary CSV file with sales data."""
    path = tmp_path / "sample.csv"
    sales_df.to_csv(path, index=False)
    return str(path)


@pytest.fixture
def large_csv_file(tmp_path, large_sales_df) -> str:
    """Large CSV file for incremental engine and GUI tests."""
    path = tmp_path / "large.csv"
    large_sales_df.to_csv(path, index=False)
    return str(path)


@pytest.fixture
def output_csv_file(tmp_path) -> str:
    """Temporary output CSV file path."""
    return str(tmp_path / "output.csv")


# ---------------------------------------------------------------------------
# Legacy / Compatibility Aliases
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_csv_file(csv_file) -> str:
    """Alias for processor and engine tests."""
    return csv_file


@pytest.fixture
def temp_output_file(output_csv_file) -> str:
    """Alias for processor and engine tests."""
    return output_csv_file


# ---------------------------------------------------------------------------
# Qt / GUI Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session", autouse=True)
def qt_env():
    """
    Force Qt to run in offscreen mode.

    Required for CI / headless testing environments.
    """
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    yield
