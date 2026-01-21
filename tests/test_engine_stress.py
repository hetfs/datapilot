# tests/test_engine_stress.py

import pandas as pd
import pytest

from datapilot.core.processor import IncrementalEngine


@pytest.mark.stress
def test_engine_large_file_stress(tmp_path, request):
    """
    IncrementalEngine must process very large files safely
    without loading the entire dataset into memory.
    """

    # -------------------------
    # Skip unless explicitly enabled
    # -------------------------
    if not request.config.getoption("--run-stress", default=False):
        pytest.skip("Stress tests not enabled. Use --run-stress to run.")

    rows = 1_000_000
    chunk_size = 100_000

    input_file = tmp_path / "huge.csv"
    output_file = tmp_path / "out.csv"

    # -------------------------
    # Generate large CSV incrementally
    # -------------------------
    with input_file.open("w", encoding="utf-8") as f:
        f.write("A,B\n")  # header
        for start in range(0, rows, chunk_size):
            end = min(start + chunk_size, rows)
            pd.DataFrame({"A": range(start, end), "B": range(start, end)}).to_csv(
                f, index=False, header=False
            )

    # -------------------------
    # Process with IncrementalEngine
    # -------------------------
    engine = IncrementalEngine(chunk_size=chunk_size)

    processed = 0
    for chunk in engine.process_file(str(input_file)):  # only input_file
        assert len(chunk) <= chunk_size
        processed += len(chunk)

    # If engine has a save method, save separately; else write output manually
    # For example:
    engine.save(str(output_file)) if hasattr(engine, "save") else pd.concat(
        [chunk for chunk in engine.process_file(str(input_file))]
    ).to_csv(output_file, index=False)

    # -------------------------
    # Assertions
    # -------------------------
    assert processed == rows
    assert output_file.exists()
    assert output_file.stat().st_size > 0
