# tests/test_cli.py

import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from datapilot.core.utils import generate_sample_data


@pytest.fixture()
def sample_csv(tmp_path: Path) -> Path:
    """Create a temporary CSV file for CLI testing."""
    df = generate_sample_data(n_rows=500, dataset_type="sales")
    path = tmp_path / "input.csv"
    df.to_csv(path, index=False)
    return path


def run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run the datapilot CLI as a subprocess."""
    return subprocess.run(
        [sys.executable, "-m", "datapilot", *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_help() -> None:
    result = run_cli(["--help"])
    assert result.returncode == 0
    assert "usage:" in result.stdout


def test_cli_version() -> None:
    result = run_cli(["--version"])
    assert result.returncode == 0
    assert "DataPilot" in result.stdout


def test_cli_basic_processing(sample_csv: Path, tmp_path: Path) -> None:
    output = tmp_path / "output.csv"
    result = run_cli([str(sample_csv), str(output)])
    assert result.returncode == 0
    assert output.exists()
    df = pd.read_csv(output)
    assert not df.empty


def test_cli_verbose_logging(sample_csv: Path, tmp_path: Path) -> None:
    output = tmp_path / "output_verbose.csv"
    result = run_cli([str(sample_csv), str(output), "--chunk-size", "100", "--verbose"])
    assert result.returncode == 0
    assert "[VERBOSE]" in result.stdout
    assert "Processing complete" in result.stdout
    assert output.exists()


def test_cli_keep_columns(sample_csv: Path, tmp_path: Path) -> None:
    output = tmp_path / "output_columns.csv"
    result = run_cli(
        [str(sample_csv), str(output), "--keep-columns", "order_id", "amount", "region"]
    )
    assert result.returncode == 0
    df = pd.read_csv(output)
    assert list(df.columns) == ["order_id", "amount", "region"]


def test_cli_missing_input_file(tmp_path: Path) -> None:
    output = tmp_path / "output.csv"
    result = run_cli([str(tmp_path / "missing.csv"), str(output)])
    assert result.returncode != 0
    assert "Input file not found" in result.stderr


def test_cli_invalid_chunk_size(sample_csv: Path, tmp_path: Path) -> None:
    output = tmp_path / "output.csv"
    result = run_cli([str(sample_csv), str(output), "--chunk-size", "-1"])
    assert result.returncode != 0
    assert "Value must be a positive integer" in result.stderr
