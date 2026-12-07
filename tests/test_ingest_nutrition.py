import os
from unittest.mock import MagicMock, call, patch
from urllib.parse import urlparse

import ingest_nutrition
import pandas as pd
import pytest
import requests
from ingest_nutrition import NUTRITION_FILES


def test_manifest_is_not_empty():
    assert len(NUTRITION_FILES) > 0


@pytest.mark.parametrize("entry", NUTRITION_FILES)
def test_manifest_entry_has_name_and_url(entry):
    assert len(entry) == 2
    name, url = entry
    assert isinstance(name, str) and name.strip()
    assert isinstance(url, str) and url.strip()


def test_manifest_names_are_unique():
    names = [name for name, _ in NUTRITION_FILES]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("name,url", NUTRITION_FILES)
def test_manifest_url_filename_matches_name(name, url):
    url_filename = url.rsplit("/", 1)[-1]
    assert url_filename.upper() == f"{name}.XPT".upper()


@pytest.mark.parametrize("name,url", NUTRITION_FILES)
def test_manifest_url_is_well_formed(name, url):
    parsed = urlparse(url)
    assert parsed.scheme == "https"
    assert parsed.netloc
    assert parsed.path.lower().endswith(".xpt")


@pytest.mark.network
@pytest.mark.parametrize("name,url", NUTRITION_FILES)
def test_manifest_url_is_accessible(name, url):
    response = requests.head(url, allow_redirects=True, timeout=30)
    assert response.status_code == 200


@pytest.fixture
def mock_get():
    """Fake requests.get returning a response with some bytes."""
    response = MagicMock(content=b"fake-xpt-bytes")
    with patch("ingest_nutrition.requests.get", return_value=response) as mock:
        yield mock


def test_download_file_saves_bytes_and_returns_path(mock_get):
    assert not os.path.exists("data/raw")  # download_file must create the folder itself

    path = ingest_nutrition.download_file(
        "DR1TOT_G", "https://example.com/DR1TOT_G.XPT"
    )

    mock_get.assert_called_once_with("https://example.com/DR1TOT_G.XPT")
    assert path == "data/raw/DR1TOT_G.xpt"
    with open(path, "rb") as f:
        assert f.read() == b"fake-xpt-bytes"


def test_download_file_works_when_directory_already_exists(mock_get):
    os.makedirs("data/raw")

    path = ingest_nutrition.download_file(
        "DR1TOT_G", "https://example.com/DR1TOT_G.XPT"
    )

    assert os.path.exists(path)


def test_download_file_raises_on_http_error_and_writes_nothing(mock_get):
    mock_get.return_value.raise_for_status.side_effect = requests.HTTPError(
        "404 Not Found"
    )

    with pytest.raises(requests.HTTPError):
        ingest_nutrition.download_file("DR1TOT_G", "https://example.com/missing.XPT")

    assert not os.path.exists("data/raw/DR1TOT_G.xpt")


@pytest.fixture
def mock_download():
    with patch(
        "ingest_nutrition.download_file", return_value="data/raw/DR1TOT_G.xpt"
    ) as mock:
        yield mock


@pytest.fixture
def mock_read_sas():
    with patch("ingest_nutrition.pd.read_sas") as mock:
        yield mock


@pytest.fixture
def mock_write():
    with patch("ingest_nutrition.write_pandas", return_value=(True, 1, 2, [])) as mock:
        yield mock


@pytest.fixture
def mock_ingest():
    with patch("ingest_nutrition.ingest_file") as mock:
        yield mock


def test_ingest_file_downloads_cleans_loads_and_reports(
    mock_download, mock_read_sas, mock_write, capsys
):
    conn = MagicMock()
    mock_read_sas.return_value = pd.DataFrame(
        {"SEQN": [1.0, 2.0], "DR1TKCAL": [5.4e-79, 1800.0]}
    )

    ingest_nutrition.ingest_file("DR1TOT_G", "https://example.com/DR1TOT_G.XPT", conn)

    mock_download.assert_called_once_with(
        "DR1TOT_G", "https://example.com/DR1TOT_G.XPT"
    )
    mock_read_sas.assert_called_once_with(
        "data/raw/DR1TOT_G.xpt", format="xport", encoding="utf-8"
    )

    args, kwargs = mock_write.call_args
    assert args[0] is conn
    assert args[2] == "DR1TOT_G"
    assert kwargs == {"auto_create_table": True, "overwrite": True}
    assert args[1]["DR1TKCAL"].tolist() == [0.0, 1800.0]

    out = capsys.readouterr().out
    assert "DR1TOT_G: 2 rows, 2 columns" in out
    assert "DR1TOT_G: loaded 2 rows, success=True" in out


def test_main_connects_ingests_every_file_and_closes(
    mock_connect, mock_ingest, expected_connect_kwargs
):
    ingest_nutrition.main()

    mock_connect.assert_called_once_with(**expected_connect_kwargs)
    mock_conn = mock_connect.return_value
    assert mock_ingest.call_args_list == [
        call(name, url, mock_conn) for name, url in NUTRITION_FILES
    ]
    mock_conn.close.assert_called_once()


@pytest.mark.parametrize("var", ["SNOWFLAKE_ACCOUNT", "SNOWFLAKE_PRIVATE_KEY_PATH"])
def test_main_fails_clearly_when_env_var_missing(monkeypatch, mock_connect, var):
    monkeypatch.delenv(var)

    with pytest.raises(KeyError, match=var):
        ingest_nutrition.main()

    mock_connect.assert_not_called()


def test_main_closes_connection_when_ingest_fails(mock_connect, mock_ingest):
    mock_ingest.side_effect = RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        ingest_nutrition.main()

    mock_connect.return_value.close.assert_called_once()
