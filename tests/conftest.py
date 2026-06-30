"""Shared fixtures pointing the app at a throwaway database."""

import pytest

from app import create_app


@pytest.fixture()
def client(tmp_path):
    database_path = str(tmp_path / "test.db")
    app = create_app(database_path)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client
