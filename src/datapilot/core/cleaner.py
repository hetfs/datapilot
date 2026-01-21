# src/datapilot/core/cleaner.py
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

import pandas as pd


class FillStrategy(str, Enum):
    """
    Strategy used to fill missing numeric values in a DataFrame.
    """

    MEAN = "mean"
    MEDIAN = "median"
    MODE = "mode"
    ZERO = "zero"


@dataclass
class CleaningConfig:
    """
    Configuration for DataCleaner.

    Backward-compatible:
    - `remove_duplicates` is an optional public API flag (tests may use it)
    - `drop_duplicates` is the canonical internal name used for cleaning
    """

    fill_strategy: FillStrategy = FillStrategy.MEAN
    drop_duplicates: bool = True
    remove_duplicates: Optional[bool] = None

    def __post_init__(self) -> None:
        """Ensure backward compatibility for remove_duplicates alias."""
        if self.remove_duplicates is not None:
            self.drop_duplicates = bool(self.remove_duplicates)

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply the configured cleaning operations to a DataFrame.
        Convenience wrapper used by CLI, GUI, and demos.
        """
        cleaner = DataCleaner(self)
        return cleaner.clean(df)


class DataCleaner:
    """
    Performs dataframe cleaning operations based on a CleaningConfig.
    Supports removing duplicates and filling missing numeric values.
    """

    def __init__(self, config: CleaningConfig) -> None:
        self.config = config

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the given DataFrame according to the config.

        - Remove duplicates if configured
        - Fill missing numeric values using the selected strategy
        """
        if df.empty:
            return df.copy()

        result = df.copy()

        # Remove duplicates
        if self.config.drop_duplicates:
            result = result.drop_duplicates(ignore_index=True)

        # Fill missing numeric columns
        numeric_cols = result.select_dtypes(include="number").columns
        for col in numeric_cols:
            if result[col].isna().any():
                result[col] = self._fill_series(result[col])

        return result

    def _fill_series(self, series: pd.Series) -> pd.Series:
        """Fill missing values in a numeric Series according to the strategy."""
        strategy = self.config.fill_strategy

        if strategy == FillStrategy.MEAN:
            return series.fillna(series.mean())
        if strategy == FillStrategy.MEDIAN:
            return series.fillna(series.median())
        if strategy == FillStrategy.MODE:
            mode = series.mode()
            return series.fillna(mode.iloc[0] if not mode.empty else 0)
        if strategy == FillStrategy.ZERO:
            return series.fillna(0)

        raise ValueError(f"Unsupported FillStrategy: {strategy}")
