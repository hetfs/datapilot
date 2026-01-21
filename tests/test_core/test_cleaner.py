# tests/test_core/test_cleaner.py
"""
Unit tests for DataPilot's DataCleaner and CleaningConfig.
Covers duplicate removal, missing value filling strategies, and edge cases.
"""

from __future__ import annotations

import pandas as pd
import pytest

from datapilot.core.cleaner import CleaningConfig, DataCleaner, FillStrategy
from datapilot.core.utils import generate_sample_data


@pytest.mark.unit
@pytest.mark.parametrize(
    "strategy",
    [FillStrategy.MEAN, FillStrategy.MEDIAN, FillStrategy.MODE, FillStrategy.ZERO],
)
def test_cleaning_strategies(strategy: FillStrategy):
    """
    Validate that DataCleaner correctly fills missing numeric values
    for all FillStrategy options.
    """
    df = generate_sample_data(50, "sales")

    # Pick first numeric column and introduce missing values
    numeric_cols = df.select_dtypes(include="number").columns
    assert numeric_cols.any(), "Sample data must contain numeric columns"
    target_col = numeric_cols[0]
    df.loc[0, target_col] = pd.NA
    df.loc[1, target_col] = pd.NA

    config = CleaningConfig(
        remove_duplicates=True,
        fill_strategy=strategy,
    )
    cleaner = DataCleaner(config)
    cleaned = cleaner.clean(df)

    # No missing numeric values remain
    for col in cleaned.select_dtypes(include="number").columns:
        assert cleaned[col].isna().sum() == 0

    # Duplicates removed
    assert len(cleaned) <= len(df)

    # Columns preserved
    assert set(cleaned.columns) == set(df.columns)


@pytest.mark.unit
def test_backward_compatibility_remove_duplicates():
    """
    Ensure remove_duplicates alias overrides drop_duplicates as expected.
    """
    df = generate_sample_data(20, "users")
    df_with_dupes = pd.concat([df, df.iloc[:3]], ignore_index=True)

    # Use remove_duplicates explicitly
    config = CleaningConfig(remove_duplicates=True)
    assert config.drop_duplicates is True

    cleaner = DataCleaner(config)
    cleaned = cleaner.clean(df_with_dupes)

    # Duplicates removed
    assert len(cleaned) == len(df)


@pytest.mark.unit
def test_no_duplicates_when_disabled():
    """
    Verify that disabling duplicate removal preserves all rows.
    """
    df = generate_sample_data(20, "sales")
    df_with_dupes = pd.concat([df, df.iloc[:3]], ignore_index=True)

    config = CleaningConfig(remove_duplicates=False)
    cleaner = DataCleaner(config)
    cleaned = cleaner.clean(df_with_dupes)

    # Duplicates preserved
    assert len(cleaned) == len(df_with_dupes)


@pytest.mark.unit
def test_empty_dataframe_handling():
    """
    Ensure that an empty DataFrame is returned unchanged.
    """
    df_empty = pd.DataFrame()
    config = CleaningConfig()
    cleaner = DataCleaner(config)
    cleaned = cleaner.clean(df_empty)

    assert cleaned.empty
    assert isinstance(cleaned, pd.DataFrame)


@pytest.mark.unit
def test_apply_wrapper_method():
    """
    Verify that CleaningConfig.apply() is a convenient wrapper around DataCleaner.clean().
    """
    df = generate_sample_data(10, "sales")
    config = CleaningConfig()
    cleaned = config.apply(df)

    assert isinstance(cleaned, pd.DataFrame)
    assert set(cleaned.columns) == set(df.columns)
