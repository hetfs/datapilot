# src/datapilot/ui/widgets.py
"""
Custom reusable UI widgets for the DataPilot application.

Provides:
- FileBrowser: file selection widget
- DataTable: DataFrame preview table
- ProgressDialog: cancellable progress dialog
- SettingsDialog: application configuration editor

All widgets are PyQt6-based and safe to import even if PyQt6 is missing.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import pandas as pd

logger = logging.getLogger(__name__)

try:
    from PyQt6.QtCore import Qt, pyqtSignal
    from PyQt6.QtGui import QBrush, QColor
    from PyQt6.QtWidgets import (
        QCheckBox,
        QComboBox,
        QDialog,
        QDialogButtonBox,
        QDoubleSpinBox,
        QFileDialog,
        QFormLayout,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QProgressBar,
        QPushButton,
        QSpinBox,
        QTableWidget,
        QTableWidgetItem,
        QTabWidget,
        QVBoxLayout,
        QWidget,
    )

    HAS_QT = True
except ImportError:  # pragma: no cover
    HAS_QT = False
    logger.warning("PyQt6 not installed. UI widgets are disabled.")


# ---------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------
if HAS_QT:

    class FileBrowser(QWidget):
        """File selection widget with a read-only path display."""

        file_selected = pyqtSignal(str)

        def __init__(self, parent: Optional[QWidget] = None) -> None:
            super().__init__(parent)
            self._selected_file: Optional[str] = None
            self._init_ui()

        def _init_ui(self) -> None:
            layout = QHBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)

            self.path_edit = QLineEdit()
            self.path_edit.setReadOnly(True)
            self.path_edit.setPlaceholderText("No file selected")
            layout.addWidget(self.path_edit, 1)

            browse_btn = QPushButton("Browse…")
            browse_btn.clicked.connect(self._browse)
            layout.addWidget(browse_btn)

        def _browse(self) -> None:
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Select File",
                "",
                "CSV Files (*.csv);;Excel Files (*.xlsx *.xls);;All Files (*.*)",
            )
            if path:
                self._selected_file = path
                self.path_edit.setText(path)
                self.file_selected.emit(path)

        def get_file(self) -> Optional[str]:
            """Return the currently selected file path."""
            return self._selected_file

    class DataTable(QTableWidget):
        """Table widget for previewing pandas DataFrames."""

        def __init__(self, parent: Optional[QWidget] = None) -> None:
            super().__init__(parent)
            self.setAlternatingRowColors(True)
            self.setSortingEnabled(True)

        def load_dataframe(self, df: pd.DataFrame, max_rows: int = 1000) -> None:
            """Load a DataFrame into the table (max `max_rows` rows)."""
            display_df = df.head(max_rows)
            self.clear()
            self.setRowCount(len(display_df))
            self.setColumnCount(len(display_df.columns))
            self.setHorizontalHeaderLabels(display_df.columns.tolist())

            for row_idx, (_, row) in enumerate(display_df.iterrows()):
                for col_idx, column in enumerate(display_df.columns):
                    value = row[column]
                    text = "" if pd.isna(value) else str(value)

                    item = QTableWidgetItem(text)

                    if pd.isna(value):
                        item.setBackground(QBrush(QColor(255, 230, 230)))

                    if pd.api.types.is_numeric_dtype(display_df[column]):
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                        )

                    self.setItem(row_idx, col_idx, item)

            self.resizeColumnsToContents()

        def get_selected_data(self) -> pd.DataFrame:
            """Return a DataFrame of currently selected cells."""
            items = self.selectedItems()
            if not items:
                return pd.DataFrame()

            rows = sorted({item.row() for item in items})
            cols = sorted({item.column() for item in items})

            data = [
                [self.item(r, c).text() if self.item(r, c) else "" for c in cols]
                for r in rows
            ]
            headers = [self.horizontalHeaderItem(c).text() for c in cols]

            return pd.DataFrame(data, columns=headers)

    class ProgressDialog(QDialog):
        """Modal progress dialog with cancellation support."""

        cancelled = pyqtSignal()

        def __init__(self, title: str = "Processing", parent: Optional[QWidget] = None):
            super().__init__(parent)
            self.setWindowTitle(title)
            self.setModal(True)
            self._init_ui()

        def _init_ui(self) -> None:
            layout = QVBoxLayout(self)

            self.progress_bar = QProgressBar()
            self.progress_bar.setRange(0, 100)
            layout.addWidget(self.progress_bar)

            self.status_label = QLabel("Initializing…")
            layout.addWidget(self.status_label)

            cancel_btn = QPushButton("Cancel")
            cancel_btn.clicked.connect(self._cancel)
            layout.addWidget(cancel_btn)

        def update(self, value: int, status: Optional[str] = None) -> None:
            """Update progress bar and optional status message."""
            self.progress_bar.setValue(value)
            if status:
                self.status_label.setText(status)

        def _cancel(self) -> None:
            """Emit cancel signal and close dialog."""
            self.cancelled.emit()
            self.reject()

    class SettingsDialog(QDialog):
        """Dialog for editing application settings."""

        settings_changed = pyqtSignal(dict)

        def __init__(self, config: Any, parent: Optional[QWidget] = None):
            super().__init__(parent)
            self.config = config
            self.setWindowTitle("Settings")
            self.setModal(True)
            self._init_ui()

        def _init_ui(self) -> None:
            layout = QVBoxLayout(self)

            tabs = QTabWidget()
            tabs.addTab(self._general_tab(), "General")
            tabs.addTab(self._processing_tab(), "Processing")
            tabs.addTab(self._output_tab(), "Output")
            layout.addWidget(tabs)

            buttons = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            buttons.accepted.connect(self.accept)
            buttons.rejected.connect(self.reject)
            layout.addWidget(buttons)

        def _general_tab(self) -> QWidget:
            widget = QWidget()
            layout = QFormLayout(widget)

            self.theme_combo = QComboBox()
            self.theme_combo.addItems(["light", "dark", "system"])
            self.theme_combo.setCurrentText(getattr(self.config, "ui_theme", "system"))

            self.scale_spin = QDoubleSpinBox()
            self.scale_spin.setRange(0.5, 3.0)
            self.scale_spin.setValue(getattr(self.config, "ui_scale", 1.0))

            self.log_combo = QComboBox()
            self.log_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
            self.log_combo.setCurrentText(getattr(self.config, "log_level", "INFO"))

            layout.addRow("Theme:", self.theme_combo)
            layout.addRow("UI Scale:", self.scale_spin)
            layout.addRow("Log Level:", self.log_combo)

            return widget

        def _processing_tab(self) -> QWidget:
            widget = QWidget()
            layout = QFormLayout(widget)

            self.max_size_spin = QSpinBox()
            self.max_size_spin.setRange(1, 2048)
            self.max_size_spin.setValue(
                getattr(self.config.processing, "max_file_size_mb", 100)
            )

            self.chunk_spin = QSpinBox()
            self.chunk_spin.setRange(1_000, 500_000)
            self.chunk_spin.setValue(
                getattr(self.config.processing, "chunk_size", 10_000)
            )

            self.parallel_cb = QCheckBox()
            self.parallel_cb.setChecked(
                getattr(self.config.processing, "parallel_processing", False)
            )

            self.workers_spin = QSpinBox()
            self.workers_spin.setRange(1, 32)
            self.workers_spin.setValue(
                getattr(self.config.processing, "max_workers", 4)
            )

            layout.addRow("Max File Size (MB):", self.max_size_spin)
            layout.addRow("Chunk Size:", self.chunk_spin)
            layout.addRow("Parallel Processing:", self.parallel_cb)
            layout.addRow("Max Workers:", self.workers_spin)

            return widget

        def _output_tab(self) -> QWidget:
            widget = QWidget()
            layout = QFormLayout(widget)

            self.format_combo = QComboBox()
            self.format_combo.addItems(["xlsx", "csv", "html"])
            self.format_combo.setCurrentText(
                getattr(self.config.output, "format", "csv")
            )

            self.charts_cb = QCheckBox()
            self.charts_cb.setChecked(
                getattr(self.config.output, "generate_charts", True)
            )

            self.summary_cb = QCheckBox()
            self.summary_cb.setChecked(
                getattr(self.config.output, "generate_summary", True)
            )

            self.preview_spin = QSpinBox()
            self.preview_spin.setRange(10, 5000)
            self.preview_spin.setValue(getattr(self.config.output, "preview_rows", 500))

            layout.addRow("Default Format:", self.format_combo)
            layout.addRow("Generate Charts:", self.charts_cb)
            layout.addRow("Generate Summary:", self.summary_cb)
            layout.addRow("Preview Rows:", self.preview_spin)

            return widget

        def accept(self) -> None:
            """Emit validated settings payload and close dialog."""
            payload: Dict[str, Any] = {
                "ui_theme": self.theme_combo.currentText(),
                "ui_scale": self.scale_spin.value(),
                "log_level": self.log_combo.currentText(),
                "processing": {
                    "max_file_size_mb": self.max_size_spin.value(),
                    "chunk_size": self.chunk_spin.value(),
                    "parallel_processing": self.parallel_cb.isChecked(),
                    "max_workers": self.workers_spin.value(),
                },
                "output": {
                    "format": self.format_combo.currentText(),
                    "generate_charts": self.charts_cb.isChecked(),
                    "generate_summary": self.summary_cb.isChecked(),
                    "preview_rows": self.preview_spin.value(),
                },
            }
            self.settings_changed.emit(payload)
            super().accept()
