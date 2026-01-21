# tests/test_gui_interactive.py
"""
Interactive GUI test for DataPilot.

Runs headless (offscreen) and verifies:
- DataPilotGUI launches correctly
- File selection triggers worker
- Incremental chunks update the table
- Cumulative metrics are produced via signals
"""

from __future__ import annotations

import os
import shutil
import tempfile

import pandas as pd
import pytest
from PyQt6.QtCore import QEventLoop, QTimer
from PyQt6.QtWidgets import QApplication

from datapilot.core.utils import generate_sample_data
from datapilot.ui.gui import DataPilotGUI

# ---------------------------------------------------------------------------
# QApplication Fixture
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def app():
    """Shared QApplication instance for GUI tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


# ---------------------------------------------------------------------------
# Temporary CSV Fixture
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_csv_file():
    """Create a temporary CSV file for GUI testing."""
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, "sample.csv")

    df = generate_sample_data(1_000, "sales")
    df.to_csv(file_path, index=False)

    yield file_path
    shutil.rmtree(temp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# Interactive GUI Test
# ---------------------------------------------------------------------------


@pytest.mark.qt
def test_gui_incremental_processing(app, temp_csv_file):
    """Test full GUI workflow with incremental processing (headless)."""
    gui = DataPilotGUI()
    gui.show()  # ensure widgets are initialized

    # Capture cumulative metrics emitted by GUI
    captured_metrics: list[pd.DataFrame] = []

    def _capture_metrics(df: pd.DataFrame):
        captured_metrics.append(df)

    gui.safe_update_chart.connect(_capture_metrics)

    # -------------------------------------------------
    # Simulate file selection
    # -------------------------------------------------
    gui.on_file_selected(temp_csv_file)

    assert gui.input_file == temp_csv_file
    assert gui.output_file.endswith("_processed.csv")

    # -------------------------------------------------
    # Start processing
    # -------------------------------------------------
    gui.start_processing()

    assert gui.worker is not None
    assert gui.start_btn.isEnabled() is False
    assert gui.cancel_btn.isEnabled() is True

    # -------------------------------------------------
    # Wait for worker to finish safely
    # -------------------------------------------------
    loop = QEventLoop()
    gui.worker.finished.connect(loop.quit)

    # Hard timeout to prevent CI hang
    QTimer.singleShot(10_000, loop.quit)
    loop.exec()

    # -------------------------------------------------
    # Verify table preview updated
    # -------------------------------------------------
    table_model = gui.data_table.model()
    assert table_model is not None
    assert table_model.rowCount() > 0
    assert table_model.columnCount() > 0

    # -------------------------------------------------
    # Verify cumulative metrics were emitted
    # -------------------------------------------------
    assert captured_metrics, "No cumulative metrics emitted"

    final_metrics = captured_metrics[-1]
    assert isinstance(final_metrics, pd.DataFrame)
    assert not final_metrics.empty
    assert {"Metric", "Value"} <= set(final_metrics.columns)
    assert "Total Rows" in final_metrics["Metric"].values

    # -------------------------------------------------
    # Verify final GUI state
    # -------------------------------------------------
    assert gui.start_btn.isEnabled() is True
    assert gui.cancel_btn.isEnabled() is False
    assert gui.progress_bar.value() == 100

    gui.close()
