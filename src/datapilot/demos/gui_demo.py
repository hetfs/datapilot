# src/datapilot/demos/gui_demo.py

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from datapilot.core.cleaner import CleaningConfig
from datapilot.core.processor import DataProcessor
from datapilot.core.utils import generate_sample_data


class DataPilotDemoGUI(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("DataPilot GUI Demo")
        self.resize(600, 400)

        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.layout = QVBoxLayout(central_widget)

        # Text output (logs)
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.layout.addWidget(self.log_output)

        # Buttons
        self.btn_generate = QPushButton("Generate Sample Data")
        self.btn_process = QPushButton("Process Data")
        self.layout.addWidget(self.btn_generate)
        self.layout.addWidget(self.btn_process)

        # Connect buttons
        self.btn_generate.clicked.connect(self.generate_sample)
        self.btn_process.clicked.connect(self.process_data)

        # Paths
        self.demo_dir: Path = Path(__file__).parent.parent
        self.input_file: Path = self.demo_dir / "sample_data_gui.csv"
        self.output_file: Path = self.demo_dir / "output_gui.csv"

    # -------------------------------
    # Logging helper
    # -------------------------------
    def log(self, message: str) -> None:
        """Log messages to GUI and console."""
        self.log_output.append(message)
        print(message)

    # -------------------------------
    # Generate sample data
    # -------------------------------
    def generate_sample(self) -> None:
        df: pd.DataFrame = generate_sample_data(n_rows=50, dataset_type="sales")
        df.to_csv(self.input_file, index=False)
        self.log(f"[INFO] Sample data generated at {self.input_file}")

    # -------------------------------
    # Process data in chunks
    # -------------------------------
    def process_data(self) -> None:
        if not self.input_file.exists():
            self.log("[ERROR] Sample data not found. Please generate it first.")
            return

        processor = DataProcessor(
            chunk_size=10, cleaning_config=CleaningConfig(), verbose=True
        )

        self.log(f"[INFO] Starting processing: {self.input_file}")
        for chunk in processor.process(self.input_file):
            # Copy chunk to avoid thread-memory issues if extended to threading later
            self.log(f"[INFO] Processed chunk: {len(chunk)} rows")

        processor.save(self.output_file)
        self.log(f"[INFO] Processing complete. Output saved at {self.output_file}")


# -------------------------------
# Main entrypoint
# -------------------------------
def main() -> None:
    app = QApplication(sys.argv)
    gui = DataPilotDemoGUI()
    gui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
