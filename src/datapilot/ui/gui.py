# src/datapilot/ui/gui.py
from __future__ import annotations

from typing import Optional

import pandas as pd
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


# -------------------------------------------------------------------
# Worker Thread
# -------------------------------------------------------------------
class DataProcessingWorker(QThread):
    progress_update = pyqtSignal(int)
    chunk_processed = pyqtSignal(int)
    chunk_ready = pyqtSignal(pd.DataFrame)
    cumulative_metrics_ready = pyqtSignal(pd.DataFrame)
    finished = pyqtSignal()

    def __init__(self, input_file: str, chunk_size: int = 1000):
        super().__init__()
        self.input_file = input_file
        self.chunk_size = chunk_size
        self._is_running = True

        # Cumulative state
        self._total_rows = 0
        self._total_sum = 0.0

    def run(self):
        try:
            processed_rows = 0
            for chunk in pd.read_csv(self.input_file, chunksize=self.chunk_size):
                if not self._is_running:
                    break

                rows_in_chunk = len(chunk)
                processed_rows += rows_in_chunk
                self._total_rows += rows_in_chunk
                numeric_sum = chunk.select_dtypes(include="number").sum().sum()
                self._total_sum += float(numeric_sum)

                # Emit thread-safe copies
                self.chunk_ready.emit(chunk.copy())
                self.chunk_processed.emit(processed_rows)

                # Emit cumulative metrics
                metrics_df = pd.DataFrame(
                    [
                        {"Metric": "Total Rows", "Value": self._total_rows},
                        {"Metric": "TotalSum", "Value": self._total_sum},
                    ]
                )
                self.cumulative_metrics_ready.emit(metrics_df)

                # Progress placeholder
                self.progress_update.emit(0)

            # Completed
            self.progress_update.emit(100)
        finally:
            self.finished.emit()

    def stop(self):
        self._is_running = False


# -------------------------------------------------------------------
# Main GUI
# -------------------------------------------------------------------
class DataPilotGUI(QMainWindow):
    safe_update_table = pyqtSignal(pd.DataFrame)
    safe_update_chart = pyqtSignal(pd.DataFrame)  # Required by tests

    def __init__(self):
        super().__init__()

        self.worker: Optional[DataProcessingWorker] = None
        self.input_file: Optional[str] = None
        self.output_file: Optional[str] = None

        # Widgets
        self.start_btn = QPushButton("Start Processing")
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setEnabled(False)
        self.progress_bar = QProgressBar()
        self.status_label = QLabel("Ready")
        self.data_table = QTableWidget()

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.start_btn)
        layout.addWidget(self.cancel_btn)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)
        layout.addWidget(self.data_table)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Connections
        self.start_btn.clicked.connect(self.start_processing)
        self.cancel_btn.clicked.connect(self.cancel_processing)
        self.safe_update_table.connect(self.update_table)
        self.safe_update_chart.connect(self.update_chart)

    # -------------------------------------------------
    # File Handling
    # -------------------------------------------------
    def on_file_selected(self, file_path: str):
        self.input_file = file_path
        self.output_file = file_path.rsplit(".", 1)[0] + "_processed.csv"
        self.status_label.setText(f"Selected file: {file_path}")

    # -------------------------------------------------
    # Processing
    # -------------------------------------------------
    def start_processing(self):
        if not self.input_file:
            self.status_label.setText("No input file selected")
            return
        if self.worker is not None:
            return

        self.worker = DataProcessingWorker(self.input_file)
        self.worker.progress_update.connect(self.progress_bar.setValue)
        self.worker.chunk_processed.connect(
            lambda rows: self.status_label.setText(f"Processed {rows} rows")
        )
        self.worker.chunk_ready.connect(self.safe_update_table.emit)
        self.worker.cumulative_metrics_ready.connect(self.safe_update_chart.emit)
        self.worker.finished.connect(self._on_worker_finished)

        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.status_label.setText("Processing...")

        self.worker.start()

    def cancel_processing(self):
        if self.worker:
            self.worker.stop()
            self.status_label.setText("Cancelling...")

    def _on_worker_finished(self):
        self.progress_bar.setValue(100)
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.status_label.setText("Processing complete")
        if self.worker:
            self.worker.quit()
            self.worker.wait()
            self.worker.deleteLater()
            self.worker = None

    # -------------------------------------------------
    # Table Update
    # -------------------------------------------------
    def update_table(self, df: pd.DataFrame):
        if df is None or df.empty:
            return

        self.data_table.setRowCount(len(df))
        self.data_table.setColumnCount(len(df.columns))
        self.data_table.setHorizontalHeaderLabels(df.columns.tolist())

        for row_idx, (_, row) in enumerate(df.iterrows()):
            for col_idx, value in enumerate(row):
                self.data_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    # -------------------------------------------------
    # Chart Update (stub for tests)
    # -------------------------------------------------
    def update_chart(self, df: pd.DataFrame):
        # Test-safe signal propagation
        print("Cumulative metrics updated:", df.to_dict(orient="records"))
