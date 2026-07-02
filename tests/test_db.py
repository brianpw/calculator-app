"""Unit tests for db.py using an in-memory SQLite database."""

import sqlite3

import pytest

import db as database


@pytest.fixture()
def mem_db() -> sqlite3.Connection:
    """Provide a fresh in-memory SQLite connection for each test."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    database.init_db(conn)
    yield conn
    conn.close()


def test_init_db_creates_table(mem_db):
    """After init_db the calculations table must exist."""
    cursor = mem_db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='calculations'"
    )
    assert cursor.fetchone() is not None


def test_insert_and_get_history(mem_db):
    """Inserted rows are returned newest-first."""
    database.insert_calculation(mem_db, "add", 1.0, 2.0, 3.0)
    database.insert_calculation(mem_db, "multiply", 4.0, 5.0, 20.0)

    history = database.get_history(mem_db)

    assert len(history) == 2
    # Newest row first — the multiply was inserted second, so it has the higher id
    assert history[0]["op"] == "multiply"
    assert history[1]["op"] == "add"


def test_get_history_empty(mem_db):
    """An empty database returns an empty list."""
    assert database.get_history(mem_db) == []


def test_insert_returns_row_id(mem_db):
    """insert_calculation returns an integer id ≥ 1."""
    row_id = database.insert_calculation(mem_db, "subtract", 10.0, 3.0, 7.0)
    assert isinstance(row_id, int)
    assert row_id >= 1


def test_history_fields(mem_db):
    """Each row from get_history has the expected keys."""
    database.insert_calculation(mem_db, "divide", 8.0, 2.0, 4.0)
    history = database.get_history(mem_db)

    assert len(history) == 1
    row = history[0]
    for key in ("id", "op", "a", "b", "result", "created_at"):
        assert key in row, f"key '{key}' missing from history row"
