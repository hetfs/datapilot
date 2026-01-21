# src/datapilot/ui/worker.py
# datapilot/ui/worker.py
import traceback

from PyQt6.QtCore import QObject, QThread, pyqtSignal

from datapilot.core.engine import IncrementalEngine


class DataProcessingWorker(QObject):
    # Signals to communicate with the GUI
    progress_updated = pyqtSignal(int)  # percent
    chunk_processed = pyqtSignal(object)  # DataFrame chunk
    cumulative_summary_ready = pyqtSignal(dict)  # cumulative metrics
    finished = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self, input_file: str, output_file: str, chunk_size: int = 1000):
        super().__init__()
        self.input_file = input_file
        self.output_file = output_file
        self.chunk_size = chunk_size
        self._stopped = False
        self.thread = QThread()
        self.moveToThread(self.thread)
        self.thread.started.connect(self.run)
        self.thread.finished.connect(self.thread.deleteLater)

    def start(self):
        self.thread.start()

    def stop(self):
        self._stopped = True

    def run(self):
        """Run the incremental engine in a thread, emit signals safely."""
        try:
            engine = IncrementalEngine(
                input_file=self.input_file,
                output_file=self.output_file,
                chunk_size=self.chunk_size,
            )

            # Connect engine signals to worker signals
            engine.progress_updated.connect(self.progress_updated.emit)
            engine.chunk_processed.connect(self.chunk_processed.emit)
            engine.cumulative_summary_ready.connect(self.cumulative_summary_ready.emit)

            # Run engine loop
            for chunk_metrics in engine.run(stop_flag=lambda: self._stopped):
                if self._stopped:
                    break  # exit cleanly if stopped

        except Exception as e:
            tb = traceback.format_exc()
            self.error_occurred.emit(f"{e}\n{tb}")
        finally:
            # Emit finished signal and clean up
            self.finished.emit()
            self.thread.quit()
            self.thread.wait()
