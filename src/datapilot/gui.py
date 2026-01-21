# src/datapilot/gui.py
"""
DataPilot GUI - fully incremental, memory-safe processing with live chart/table.
"""

import logging
from pathlib import Path
from typing import Optional

import pandas as pd
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from datapilot.models.config import AppConfig
from datapilot.ui.widgets import DataTable, FileBrowser
from datapilot.ui.worker import DataProcessingWorker

logger = logging.getLogger(__name__)

try:
    import pyqtgraph as pg

    HAS_PYQTGRAPH = True
except ImportError:
    HAS_PYQTGRAPH = False
    logger.warning("pyqtgraph not installed. Charts will not be displayed.")


class DataPilotGUI(QMainWindow):
    """Main GUI for DataPilot with fully incremental processing."""

    # Thread-safe intermediate signals
    safe_update_table = pyqtSignal(pd.DataFrame)
    safe_update_chart = pyqtSignal(pd.DataFrame)

    def __init__(self, config: Optional[AppConfig] = None):
        super().__init__()
        self.config = config or AppConfig()
        self.setWindowTitle(f"{self.config.app_name} v{self.config.version}")
        self.resize(1200, 800)

        # Central widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)

        # File browser
        self.file_browser = FileBrowser()
        self.file_browser.file_selected.connect(self.on_file_selected)
        self.main_layout.addWidget(self.file_browser)

        # Buttons layout
        self.buttons_layout = QHBoxLayout()
        self.start_btn = QPushButton("Start Processing")
        self.start_btn.clicked.connect(self.start_processing)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.cancel_processing)
        self.cancel_btn.setEnabled(False)
        self.buttons_layout.addWidget(self.start_btn)
        self.buttons_layout.addWidget(self.cancel_btn)
        self.main_layout.addLayout(self.buttons_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.main_layout.addWidget(self.progress_bar)

        # Tabs for table and chart
        self.tabs = QTabWidget()
        self.table_tab = QWidget()
        self.chart_tab = QWidget()
        self.tabs.addTab(self.table_tab, "Data Table")
        self.tabs.addTab(self.chart_tab, "Summary Chart")
        self.main_layout.addWidget(self.tabs)

        # Data table
        self.data_table = DataTable()
        table_layout = QVBoxLayout(self.table_tab)
        table_layout.addWidget(self.data_table)

        # Chart
        chart_layout = QVBoxLayout(self.chart_tab)
        if HAS_PYQTGRAPH:
            self.chart_widget = pg.PlotWidget(title="Cumulative Metrics")
            self.chart_widget.showGrid(x=True, y=True)
            chart_layout.addWidget(self.chart_widget)
        else:
            chart_layout.addWidget(
                QLabel("pyqtgraph not installed. Chart unavailable.")
            )

        # Worker and thread placeholders
        self.worker: Optional[DataProcessingWorker] = None
        self.thread: Optional[QThread] = None
        self.input_file: Optional[str] = None
        self.output_file: Optional[str] = None
        self.cumulative_df: pd.DataFrame = pd.DataFrame()

        # Connect safe signals to GUI slots
        self.safe_update_table.connect(self.update_table)
        self.safe_update_chart.connect(self.update_chart)

    # -------------------------
    # File Handling
    # -------------------------
    def on_file_selected(self, file_path: str):
        """Callback when a file is selected."""
        self.input_file = file_path
        input_path = Path(file_path)
        self.output_file = str(
            input_path.with_name(f"{input_path.stem}_processed{input_path.suffix}")
        )
        logger.info(f"Selected input file: {self.input_file}")

    # -------------------------
    # Processing
    # -------------------------
    def start_processing(self):
        """Start incremental processing using the unified engine (thread-safe)."""
        if not self.input_file:
            logger.warning("No file selected.")
            return

        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Processing...")

        if not getattr(self, "output_file", None):
            input_path = Path(self.input_file)
            self.output_file = str(
                input_path.with_name(f"{input_path.stem}_processed{input_path.suffix}")
            )

        # Initialize worker
        self.worker = DataProcessingWorker(
            input_file=self.input_file,
            output_file=self.output_file,
            chunk_size=self.config.processing.chunk_size,
        )

        # Connect worker signals to thread-safe GUI updates
        self.worker.chunk_processed.connect(self.safe_update_table.emit)
        self.worker.cumulative_summary_ready.connect(self.safe_update_chart.emit)
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.finished.connect(self.processing_finished)

        # Run worker in dedicated thread
        self.thread = QThread()
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)

        # Cleanup after thread finishes
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def cancel_processing(self):
        """Cancel processing gracefully."""
        if self.worker:
            self.worker.stop()
        self.cancel_btn.setEnabled(False)
        self.start_btn.setEnabled(True)

    def update_progress(self, percent: int, status: str = ""):
        """Update progress bar safely."""
        self.progress_bar.setValue(percent)
        if status:
            self.progress_bar.setFormat(status)

    # -------------------------
    # Table Update
    # -------------------------
    def update_table(self, chunk: pd.DataFrame):
        """Preview latest chunk safely (max 1000 rows)."""
        if chunk is None or chunk.empty:
            return
        self.data_table.load_dataframe(chunk.copy(), max_rows=1000)

    # -------------------------
    # Chart Update
    # -------------------------
    def update_chart(self, cumulative_df: pd.DataFrame):
        """Update summary chart incrementally."""
        if cumulative_df is None or cumulative_df.empty or not HAS_PYQTGRAPH:
            return

        self.cumulative_df = cumulative_df.copy()
        self.chart_widget.clear()
        x_labels = cumulative_df["Metric"].tolist()
        y_values = cumulative_df["Value"].tolist()

        bg = pg.BarGraphItem(
            x=range(len(x_labels)), height=y_values, width=0.6, brush="skyblue"
        )
        self.chart_widget.addItem(bg)
        self.chart_widget.getAxis("bottom").setTicks(
            [list(zip(range(len(x_labels)), x_labels))]
        )

    # -------------------------
    # Processing Finished
    # -------------------------
    def processing_finished(self):
        """Finalize UI after processing completes."""
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat("Processing complete")
        logger.info(f"Processing complete. Output saved to {self.output_file}")
