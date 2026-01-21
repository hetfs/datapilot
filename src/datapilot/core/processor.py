# src/datapilot/core/processor.py
from __future__ import annotations

from pathlib import Path
from typing import Generator, Iterable

import pandas as pd

from datapilot.core.cleaner import CleaningConfig
from datapilot.core.utils import safe_read_csv


class IncrementalEngine:
    """
    Incrementally processes CSV files in chunks and tracks cumulative metrics.
    """

    def __init__(self, chunk_size: int = 100_000) -> None:
        self.chunk_size = chunk_size
        self._rows_processed = 0
        self._chunks_processed = 0

    def process_file(self, csv_path: str | Path) -> Generator[pd.DataFrame, None, None]:
        """
        Read and yield CSV data in chunks while updating metrics.
        """
        for chunk in pd.read_csv(csv_path, chunksize=self.chunk_size):
            self._chunks_processed += 1
            self._rows_processed += len(chunk)
            yield chunk

    def get_cumulative_metrics(self) -> pd.DataFrame:
        """
        Return cumulative processing metrics in long-form DataFrame format.
        Uses standardized metric names: "Total Rows" and "Chunks Processed".
        """
        return pd.DataFrame(
            {
                "Metric": ["Total Rows", "Chunks Processed"],
                "Value": [self._rows_processed, self._chunks_processed],
            }
        )


class DataProcessor:
    """
    High-level processor that cleans data incrementally and writes output.
    """

    def __init__(
        self,
        *,
        chunk_size: int = 100_000,
        cleaning_config: CleaningConfig | None = None,
        verbose: bool = False,
    ) -> None:
        self.chunk_size = chunk_size
        self.cleaning_config = cleaning_config or CleaningConfig()
        self.verbose = verbose
        self._processed_chunks: list[pd.DataFrame] = []

    def process(
        self,
        csv_path: str | Path,
        *,
        columns_to_keep: Iterable[str] | None = None,
    ) -> Generator[pd.DataFrame, None, None]:
        """
        Process a CSV file incrementally and yield cleaned chunks.
        """
        for chunk in safe_read_csv(csv_path, chunksize=self.chunk_size):
            if columns_to_keep is not None:
                missing = set(columns_to_keep) - set(chunk.columns)
                if missing:
                    raise KeyError(f"Missing columns: {sorted(missing)}")
                chunk = chunk[list(columns_to_keep)]

            cleaned = self.cleaning_config.apply(chunk)
            self._processed_chunks.append(cleaned)

            if self.verbose:
                print(f"[VERBOSE] Processed chunk with {len(cleaned)} rows")

            yield cleaned

        if self.verbose:
            print("Processing complete")

    def save(self, output_path: str | Path) -> None:
        """
        Save all processed chunks to a single CSV file.
        """
        if not self._processed_chunks:
            raise RuntimeError("No processed data to save")

        df = pd.concat(self._processed_chunks, ignore_index=True)
        df.to_csv(output_path, index=False)
