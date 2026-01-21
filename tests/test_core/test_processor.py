# tests/test_core/test_processor.py
"""
Unit and integration tests for DataPilot's core processor.
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import pytest

from datapilot.core.processor import DataProcessor, IncrementalEngine
from datapilot.core.utils import generate_sample_data


@pytest.fixture()
def temp_csv_file(tmp_path: Path) -> Path:
    """Create a temporary CSV file for testing."""
    df = generate_sample_data(n_rows=500)
    path = tmp_path / "sample.csv"
    df.to_csv(path, index=False)
    return path


@pytest.fixture()
def temp_output_file(tmp_path: Path) -> Path:
    """Temporary path for output CSV file."""
    return tmp_path / "output.csv"


# ---------------------------------------------------------
# IncrementalEngine tests
# ---------------------------------------------------------


@pytest.mark.integration
def test_incremental_engine_metrics(temp_csv_file: Path) -> None:
    """
    IncrementalEngine should process CSV files in chunks
    and expose cumulative metrics without saving output.
    """
    engine = IncrementalEngine(chunk_size=200)
    total_rows = 0
    processed_chunks = 0
    last_metrics_df = None

    for chunk in engine.process_file(temp_csv_file):
        # Chunk validations
        assert isinstance(chunk, pd.DataFrame)
        assert not chunk.empty
        assert len(chunk) <= 200

        total_rows += len(chunk)
        processed_chunks += 1

        # Metrics validation
        metrics_df = engine.get_cumulative_metrics()
        assert isinstance(metrics_df, pd.DataFrame)
        assert {"Metric", "Value"}.issubset(metrics_df.columns)
        last_metrics_df = metrics_df

    # Ensure actual processing happened
    assert processed_chunks > 0
    assert total_rows > 0
    assert last_metrics_df is not None

    # Validate metrics values
    metrics_dict = dict(zip(last_metrics_df["Metric"], last_metrics_df["Value"]))
    assert metrics_dict["Total Rows"] == total_rows
    assert metrics_dict["Chunks Processed"] == processed_chunks


# ---------------------------------------------------------
# DataProcessor tests
# ---------------------------------------------------------


@pytest.mark.integration
def test_data_processor_chunking_and_save(
    temp_csv_file: Path, temp_output_file: Path
) -> None:
    """
    DataProcessor should process CSV in chunks, clean it, and save output.
    """
    processor = DataProcessor(chunk_size=200, verbose=True)
    processed_chunks = 0

    for chunk in processor.process(temp_csv_file):
        processed_chunks += 1
        assert isinstance(chunk, pd.DataFrame)
        assert not chunk.empty

    # Ensure chunks were processed
    assert processed_chunks > 0

    # Save and validate output
    processor.save(temp_output_file)
    assert os.path.isfile(temp_output_file)

    # Verify saved CSV has data
    df = pd.read_csv(temp_output_file)
    assert not df.empty
    assert len(df) >= 500  # At least as many rows as original
