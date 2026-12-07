import pandas as pd

NEAR_ZERO_THRESHOLD = 1e-30


def zero_out_near_zero(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with near-zero numeric values set to 0.

    XPT files can contain float noise (e.g. 5.4e-79) that Snowflake rejects.
    NaNs are left as NaN so missing data stays missing.
    """
    df = df.copy()
    num_cols = df.select_dtypes("number").columns
    df[num_cols] = df[num_cols].mask(df[num_cols].abs() < NEAR_ZERO_THRESHOLD, 0)
    return df
