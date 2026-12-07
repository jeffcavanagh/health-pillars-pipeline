from unittest.mock import patch

import ingest_demo
import pandas as pd
import pytest


@pytest.fixture
def mock_read_sas():
    with patch("ingest_demo.pd.read_sas") as mock:
        yield mock


@pytest.fixture
def mock_write():
    with patch("ingest_demo.write_pandas", return_value=(True, 1, 2, [])) as mock:
        yield mock


def test_demo_main_reads_cleans_loads_and_closes(
    mock_read_sas, mock_connect, mock_write, expected_connect_kwargs, capsys
):
    mock_read_sas.return_value = pd.DataFrame(
        {"SEQN": [1.0, 2.0], "RIDAGEYR": [5.4e-79, 34.0]}
    )
    mock_conn = mock_connect.return_value

    ingest_demo.main()

    mock_read_sas.assert_called_once_with(
        "data/raw/DEMO_G.xpt", format="xport", encoding="utf-8"
    )
    mock_connect.assert_called_once_with(**expected_connect_kwargs)
    args, kwargs = mock_write.call_args
    assert args[0] is mock_conn
    assert args[2] == "DEMO_G"
    assert kwargs == {"auto_create_table": True, "overwrite": True}
    assert args[1]["RIDAGEYR"].tolist() == [0.0, 34.0]
    mock_conn.close.assert_called_once()

    out = capsys.readouterr().out
    assert "(2, 2)" in out
    assert "True 2" in out


def test_demo_main_closes_connection_when_load_fails(
    mock_read_sas, mock_connect, mock_write
):
    mock_read_sas.return_value = pd.DataFrame({"a": [1.0]})
    mock_write.side_effect = RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        ingest_demo.main()

    mock_connect.return_value.close.assert_called_once()
