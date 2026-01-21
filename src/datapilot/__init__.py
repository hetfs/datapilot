# src/datapilot/__init__.py
"""
DataPilot
---------
Incremental CSV and Excel data processing with CLI and GUI support.
"""

from __future__ import annotations

from datapilot.core import (
    CleaningConfig,
    DataCleaner,
    DataProcessor,
    FillStrategy,
    generate_sample_data,
)

__all__ = [
    "CleaningConfig",
    "DataCleaner",
    "DataProcessor",
    "FillStrategy",
    "generate_sample_data",
]

__version__ = "0.1.0"
