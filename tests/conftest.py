import socket
from unittest.mock import patch

import pytest


@pytest.fixture
def mock_connect():
    """Replace snowflake.connector.connect; mock_connect.return_value is the fake connection."""
    with patch("snowflake.connector.connect") as mock:
        yield mock


@pytest.fixture
def expected_connect_kwargs():
    """Connection settings both ingest scripts are expected to use (env vars come from fake_snowflake_env)."""
    return {
        "account": "test_account",
        "user": "DBT_USER",
        "private_key_file": "/fake/key.p8",
        "role": "DBT_ROLE",
        "warehouse": "DBT_WH",
        "database": "HEALTH_PILLARS",
        "schema": "RAW",
    }


@pytest.fixture(autouse=True)
def fake_snowflake_env(monkeypatch):
    """Use fake credentials so tests never depend on a real .env file."""
    monkeypatch.setenv("SNOWFLAKE_ACCOUNT", "test_account")
    monkeypatch.setenv("SNOWFLAKE_PRIVATE_KEY_PATH", "/fake/key.p8")


@pytest.fixture(autouse=True)
def run_in_tmp_dir(tmp_path, monkeypatch):
    """Scripts use relative paths like data/raw, so run each test in a throwaway folder."""
    monkeypatch.chdir(tmp_path)


@pytest.fixture(autouse=True)
def block_network(request, monkeypatch):
    """Fail loudly if a test tries a real network call instead of using a mock.

    Tests marked @pytest.mark.network are the exception and may use the internet.
    """
    if request.node.get_closest_marker("network"):
        return

    def guard(*args, **kwargs):
        raise RuntimeError("Real network access attempted in a test; mock it instead.")

    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket, "create_connection", guard)
