# src/datapilot/core/engine.py
import pandas as pd
from PyQt6.QtCore import QObject, pyqtSignal


class IncrementalEngine(QObject):
    # Signals for GUI updates
    progress_updated = pyqtSignal(int)
    chunk_processed = pyqtSignal(object)  # DataFrame
    cumulative_summary_ready = pyqtSignal(dict)

    def __init__(self, input_file: str, output_file: str, chunk_size: int = 1000):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file
        self.chunk_size = chunk_size
        self.total_rows = 0
        self.total_sum = 0.0

    def run(self, stop_flag=lambda: False):
        """Process CSV incrementally, emit signals after each chunk."""
        try:
            chunk_iter = pd.read_csv(self.input_file, chunksize=self.chunk_size)

            for i, chunk in enumerate(chunk_iter, start=1):
                if stop_flag():
                    break

                # Example processing: sum numeric columns
                chunk_sum = chunk.select_dtypes(include="number").sum().sum()
                self.total_rows += len(chunk)
                self.total_sum += chunk_sum

                # Emit chunk processed
                self.chunk_processed.emit(chunk.copy())

                # Emit cumulative metrics
                self.cumulative_summary_ready.emit(
                    {
                        "Metric": ["Total Rows", "TotalSum"],
                        "Value": [self.total_rows, self.total_sum],
                    }
                )

                # Emit progress (approximate)
                progress = int((self.total_rows / self._estimate_total_rows()) * 100)
                self.progress_updated.emit(min(progress, 100))

                # Yield control to allow GUI updates
                yield {"rows": self.total_rows, "sum": self.total_sum}

        except Exception:
            raise  # propagate to worker for error signal

    def _estimate_total_rows(self):
        """Estimate total rows in CSV for progress calculation."""
        try:
            with open(self.input_file, "r", encoding="utf-8") as f:
                for i, _ in enumerate(f, start=1):
                    pass
            return max(i - 1, 1)  # exclude header
        except Exception:
            return 1  # fallback
