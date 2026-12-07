import os

import pandas as pd
import snowflake.connector
from data_cleaning import zero_out_near_zero
from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas

load_dotenv()

DEMO_FILE_PATH = "data/raw/DEMO_G.xpt"


def main():
    # read demographics data as sample
    df = pd.read_sas(DEMO_FILE_PATH, format="xport", encoding="utf-8")
    print(df.shape)
    print(df.head())

    df = zero_out_near_zero(df)

    # create snowflake connection
    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user="DBT_USER",
        private_key_file=os.environ["SNOWFLAKE_PRIVATE_KEY_PATH"],
        role="DBT_ROLE",
        warehouse="DBT_WH",
        database="HEALTH_PILLARS",
        schema="RAW",
    )

    try:
        success, _nchunks, nrows, _ = write_pandas(
            conn, df, "DEMO_G", auto_create_table=True, overwrite=True
        )
        print(success, nrows)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
