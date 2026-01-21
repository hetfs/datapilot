# tests/test_core/test_utils.py

import pandas as pd
import pytest

from datapilot.core.utils import generate_sample_data


@pytest.mark.unit
@pytest.mark.parametrize(
    ("dataset_type", "rows"),
    [
        ("sales", 10),
        ("users", 20),  # aligned with generator
    ],
)
def test_generate_sample_data(dataset_type, rows):
    """
    generate_sample_data should return a valid DataFrame
    with requested rows and expected columns.
    """
    df = generate_sample_data(rows, dataset_type)

    # Type and shape validation
    assert isinstance(df, pd.DataFrame)
    assert len(df) == rows
    assert not df.empty

    # Column validation
    if dataset_type == "sales":
        expected_columns = {"order_id", "amount", "region"}
    elif dataset_type == "users":
        expected_columns = {"user_id", "age", "country"}
    else:
        pytest.fail(f"Unsupported dataset_type: {dataset_type}")

    assert expected_columns.issubset(df.columns)

    # Data integrity validation
    assert not df.isnull().any().any()
