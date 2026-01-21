# src/datapilot/demos/basic_usage.py

from __future__ import annotations

from pathlib import Path

import pandas as pd

from datapilot.core.cleaner import CleaningConfig
from datapilot.core.processor import DataProcessor
from datapilot.core.utils import generate_sample_data


def main() -> None:
    """
    Minimal demo showing how to process a CSV file with DataProcessor.
    Generates a small sample dataset, processes it in chunks, and saves the output.
    """

    # -------------------------------
    # Paths
    # -------------------------------
    demo_dir: Path = Path(__file__).parent.parent
    input_file: Path = demo_dir / "sample_data.csv"
    output_file: Path = demo_dir / "output_basic.csv"

    # -------------------------------
    # Generate sample CSV if missing
    # -------------------------------
    if not input_file.exists():
        print(f"[INFO] Generating sample data at {input_file}")
        df: pd.DataFrame = generate_sample_data(n_rows=100, dataset_type="sales")
        df.to_csv(input_file, index=False)

    # -------------------------------
    # Initialize DataProcessor
    # -------------------------------
    processor = DataProcessor(
        chunk_size=20, cleaning_config=CleaningConfig(), verbose=True
    )

    # -------------------------------
    # Process file in chunks
    # -------------------------------
    print(f"[INFO] Processing {input_file}")
    for chunk in processor.process(input_file):
        if processor.verbose:
            print(f"[INFO] Chunk processed: {len(chunk)} rows")

    # -------------------------------
    # Save processed CSV
    # -------------------------------
    processor.save(output_file)
    print(f"[INFO] Demo complete: processed data saved at {output_file}")


if __name__ == "__main__":
    main()
