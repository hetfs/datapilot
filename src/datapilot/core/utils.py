# src/datapilot/core/utils.py

"""
Utility functions for DataPilot: sample data generation, file handling,
validation, chunking, and human-readable formatting.
"""

from __future__ import annotations

import logging
import random
from datetime import datetime, timedelta
from typing import Generator, List, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# -------------------------------------------------------------------
# Sample Data Generators
# -------------------------------------------------------------------


def generate_sample_data(
    n_rows: int | None = None,
    dataset_type: str = "sales",
    *,
    rows: int | None = None,
) -> pd.DataFrame:
    """
    Generate sample DataFrame for testing and demos.

    Supports both:
      - generate_sample_data(50, "sales")
      - generate_sample_data(rows=50)
    """

    if n_rows is None:
        n_rows = rows if rows is not None else 100

    if dataset_type == "sales":
        return pd.DataFrame(
            {
                "order_id": range(1, n_rows + 1),
                "amount": np.random.uniform(10, 500, size=n_rows).round(2),
                "region": np.random.choice(
                    ["North", "South", "East", "West"], size=n_rows
                ),
            }
        )

    if dataset_type == "users":
        return pd.DataFrame(
            {
                "user_id": range(1, n_rows + 1),
                "age": np.random.randint(18, 70, size=n_rows),
                "country": np.random.choice(
                    ["US", "FR", "DE", "NG", "GH"], size=n_rows
                ),
            }
        )

    raise ValueError(f"Unsupported dataset_type: {dataset_type}")


# -------------------------------------------------------------------
# Utilities
# -------------------------------------------------------------------


def format_file_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"


def validate_dataframe(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    issues: List[str] = []

    if df.empty:
        issues.append("DataFrame is empty")

    nan_cols = df.columns[df.isna().all()].tolist()
    if nan_cols:
        issues.append(f"All-NaN columns: {', '.join(nan_cols)}")

    if len(df.columns) != len(set(df.columns)):
        issues.append("Duplicate column names detected")

    return not issues, issues


def chunk_dataframe(
    df: pd.DataFrame, chunk_size: int = 10_000
) -> Generator[pd.DataFrame, None, None]:
    for start in range(0, len(df), chunk_size):
        yield df.iloc[start : start + chunk_size].copy()


def safe_read_csv(file_path: str, **kwargs) -> pd.DataFrame:
    try:
        return pd.read_csv(file_path, **kwargs)
    except UnicodeDecodeError:
        for enc in ("utf-8", "latin-1", "cp1252", "iso-8859-1"):
            try:
                return pd.read_csv(file_path, encoding=enc, **kwargs)
            except UnicodeDecodeError:
                continue

        logger.warning(
            "Fallback encoding used with replacement for file: %s", file_path
        )
        return pd.read_csv(file_path, encoding="utf-8", errors="replace", **kwargs)
