import numpy as np
import pandas as pd

from data_cleaning import zero_out_near_zero


def test_near_zero_floats_become_zero():
    df = pd.DataFrame({"x": [5.4e-79, -5.4e-79, 1e-31, 0.0]})

    result = zero_out_near_zero(df)

    assert result["x"].tolist() == [0.0, 0.0, 0.0, 0.0]


def test_values_at_or_above_threshold_are_kept():
    df = pd.DataFrame({"x": [1e-30, -1e-30, 1e-29]})

    result = zero_out_near_zero(df)

    assert result["x"].tolist() == [1e-30, -1e-30, 1e-29]


def test_nan_stays_nan():
    df = pd.DataFrame({"x": [np.nan, 5.4e-79, 2.5]})

    result = zero_out_near_zero(df)

    assert np.isnan(result["x"].iloc[0])
    assert result["x"].iloc[1] == 0.0
    assert result["x"].iloc[2] == 2.5


def test_normal_values_and_non_numeric_columns_are_unchanged():
    df = pd.DataFrame({"num": [1.5, -3.0, 100.0], "text": ["a", "b", "c"]})

    result = zero_out_near_zero(df)

    pd.testing.assert_frame_equal(result, df)


def test_input_dataframe_is_not_modified():
    df = pd.DataFrame({"x": [5.4e-79, 1.0]})

    zero_out_near_zero(df)

    assert df["x"].tolist() == [5.4e-79, 1.0]
