"""Tests for the SQLite persistence layer using a throwaway database."""

import pytest

import db


@pytest.fixture()
def temp_db(tmp_path):
    database_path = str(tmp_path / "test.db")
    db.init_db(database_path)
    return database_path


def _table_exists(database_path):
    with db.get_connection(database_path) as connection:
        row = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='calculations'"
        ).fetchone()
    return row is not None


def test_init_db_creates_table(temp_db):
    assert _table_exists(temp_db)


def test_insert_calculation_returns_id_and_stores_fields(temp_db):
    new_id = db.insert_calculation("add", 2.0, 3.0, 5.0, temp_db)
    assert new_id == 1

    history = db.get_history(temp_db)
    assert len(history) == 1
    row = history[0]
    assert row["op"] == "add"
    assert row["a"] == 2.0
    assert row["b"] == 3.0
    assert row["result"] == 5.0


def test_get_history_newest_first(temp_db):
    db.insert_calculation("add", 1.0, 1.0, 2.0, temp_db)
    db.insert_calculation("multiply", 2.0, 3.0, 6.0, temp_db)

    history = db.get_history(temp_db)
    assert [row["id"] for row in history] == [2, 1]
    assert set(history[0].keys()) == {"id", "op", "a", "b", "result", "created_at"}
