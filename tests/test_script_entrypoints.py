import runpy
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
from ingest_nutrition import NUTRITION_FILES

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def run_script_as_main(name):
    runpy.run_path(str(SCRIPTS_DIR / name), run_name="__main__")


def test_ingest_nutrition_runs_main_when_executed(mock_connect):
    response = MagicMock(content=b"fake")
    df = pd.DataFrame({"a": [1.0]})

    with (
        patch("dotenv.load_dotenv"),
        patch("requests.get", return_value=response),
        patch("pandas.read_sas", return_value=df),
        patch(
            "snowflake.connector.pandas_tools.write_pandas",
            return_value=(True, 1, 1, []),
        ) as mock_write,
    ):
        run_script_as_main("ingest_nutrition.py")

    assert mock_write.call_count == len(NUTRITION_FILES)


def test_ingest_demo_runs_main_when_executed(mock_connect):
    df = pd.DataFrame({"a": [1.0]})

    with (
        patch("dotenv.load_dotenv"),
        patch("pandas.read_sas", return_value=df),
        patch(
            "snowflake.connector.pandas_tools.write_pandas",
            return_value=(True, 1, 1, []),
        ) as mock_write,
    ):
        run_script_as_main("ingest_demo.py")

    mock_write.assert_called_once()
