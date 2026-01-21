# tests/test_gui.py
"""
Non-blocking GUI unit tests for DataPilot.

Validates signal wiring between GUI and IncrementalEngine worker.
Uses offscreen Qt rendering for CI and ensures deterministic progress bar behavior.
"""

from __future__ import annotations

import os
import shutil
import tempfile
import warnings
from pathlib import Path

import pandas as pd
import pytest

from datapilot.core.utils import generate_sample_data
from datapilot.ui.gui import DataPilotGUI

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_csv():
    """Create a temporary CSV file for GUI testing."""
    temp_dir = tempfile.mkdtemp()
    try:
        path = os.path.join(temp_dir, "input.csv")
        df = generate_sample_data(500, "sales")
        df.to_csv(path, index=False)
        yield path
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def gui(qtbot):
    """Initialize GUI in offscreen mode with deterministic progress bar."""
    # Suppress Qt warnings about fonts for CI
    warnings.filterwarnings(
        "ignore",
        message=r".*QFontDatabase: Cannot find font directory.*",
        category=UserWarning,
    )

    widget = DataPilotGUI()
    qtbot.addWidget(widget)

    # Force deterministic progress bar
    widget.progress_bar.setMinimum(0)
    widget.progress_bar.setMaximum(100)
    widget.progress_bar.setValue(0)

    widget.show()
    return widget


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.qt
def test_gui_initial_state(gui):
    """GUI loads with expected default state."""
    assert gui.input_file is None
    assert gui.worker is None
    assert gui.start_btn.isEnabled() is True
    assert gui.cancel_btn.isEnabled() is False
    assert gui.progress_bar.value() == 0  # deterministic


@pytest.mark.qt
def test_file_selection_updates_state(gui, temp_csv):
    """Selecting a file updates GUI internal state."""
    gui.on_file_selected(temp_csv)

    assert gui.input_file == temp_csv
    assert gui.output_file.endswith("_processed.csv")
    assert gui.start_btn.isEnabled() is True
    assert gui.cancel_btn.isEnabled() is False


@pytest.mark.qt
def test_processing_lifecycle(qtbot, gui, temp_csv):
    """Verify GUI state transitions during processing."""
    gui.on_file_selected(temp_csv)

    gui.start_processing()

    assert gui.worker is not None
    assert gui.start_btn.isEnabled() is False
    assert gui.cancel_btn.isEnabled() is True

    with qtbot.waitSignal(gui.worker.finished, timeout=10_000):
        pass

    # After processing completes
    assert gui.start_btn.isEnabled() is True
    assert gui.cancel_btn.isEnabled() is False
    assert gui.progress_bar.value() == 100


@pytest.mark.qt
def test_chunk_updates(gui, qtbot, temp_csv):
    """Verify chunk updates propagate to the data table safely."""
    gui.on_file_selected(temp_csv)

    captured = {}

    def capture_chunk(df):
        # Always copy df to prevent thread-memory issues
        captured["chunk"] = df.copy()

    gui.safe_update_table.connect(capture_chunk)
    gui.start_processing()

    with qtbot.waitSignal(gui.worker.finished, timeout=10_000):
        pass

    assert "chunk" in captured
    assert isinstance(captured["chunk"], pd.DataFrame)
    assert not captured["chunk"].empty
    assert gui.data_table.rowCount() > 0


@pytest.mark.qt
def test_cumulative_metrics(gui, qtbot, temp_csv):
    """Verify cumulative metrics propagate correctly and safely."""
    gui.on_file_selected(temp_csv)

    captured_metrics = {}

    def capture_metrics(df: pd.DataFrame):
        # Convert DataFrame to dict for easier assertions
        captured_metrics.update(df.set_index("Metric")["Value"].to_dict())

    gui.safe_update_chart.connect(capture_metrics)
    gui.start_processing()

    with qtbot.waitSignal(gui.worker.finished, timeout=10_000):
        pass

    assert "Total Rows" in captured_metrics
    assert captured_metrics["Total Rows"] > 0
