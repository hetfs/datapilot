# src/datapilot/core/__init__.py
"""
DataPilot Core API
------------------
Low-level data processing, cleaning, and utility functions.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Cleaner
# ---------------------------------------------------------------------------
from datapilot.core.cleaner import CleaningConfig, DataCleaner, FillStrategy

# ---------------------------------------------------------------------------
# Processor
# ---------------------------------------------------------------------------
from datapilot.core.processor import DataProcessor

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------
from datapilot.core.utils import generate_sample_data

# ---------------------------------------------------------------------------
# Exposed Core API
# ---------------------------------------------------------------------------
__all__ = [
    # Cleaner
    "CleaningConfig",
    "DataCleaner",
    "FillStrategy",
    # Processor
    "DataProcessor",
    # Utilities
    "generate_sample_data",
]
