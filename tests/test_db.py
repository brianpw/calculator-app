"""Tests for the SQLite persistence layer."""

import sqlite3

import pytest

from calculator.app import create_app
from calculator.db import (
    fetch_calculations,
    get_database_path,
    init_db,
    insert_calculation,
)

EXPECTED_COLUMNS = {"id", "op", "a", "b", "result", "created_at"}


@pytest.fixture
def database_path(tmp_path):
    """Provide a path to a freshly initialised temporary database."""
    path = tmp_path / "calculator.db"
    init_db(path)
    return path


def read_column_names(path):
    """Return the set of column names on the calculations table."""
    connection = sqlite3.connect(str(path))
    try:
        rows = connection.execute("PRAGMA table_info(calculations)").fetchall()
    finally:
        connection.close()
    return {row[1] for row in rows}


def test_init_db_creates_calculations_table(database_path):
    """The schema matches the columns the spec defines."""
    assert read_column_names(database_path) == EXPECTED_COLUMNS


def test_init_db_is_idempotent(database_path):
    """Re-initialising an existing database does not raise."""
    init_db(database_path)

    assert read_column_names(database_path) == EXPECTED_COLUMNS


def test_init_db_preserves_existing_rows(database_path):
    """Re-initialising keeps previously stored calculations."""
    insert_calculation(database_path, "add", 2, 3, 5)

    init_db(database_path)

    assert len(fetch_calculations(database_path)) == 1


def test_insert_calculation_returns_integer_id(database_path):
    """Inserting reports the primary key assigned to the new row."""
    row_id = insert_calculation(database_path, "add", 2, 3, 5)

    assert isinstance(row_id, int)
    assert row_id == 1


def test_insert_calculation_assigns_increasing_ids(database_path):
    """Each insert receives a distinct, increasing id."""
    first_id = insert_calculation(database_path, "add", 2, 3, 5)
    second_id = insert_calculation(database_path, "multiply", 2, 3, 6)

    assert second_id > first_id


def test_fetch_calculations_returns_dicts_with_expected_keys(database_path):
    """Stored rows come back as dicts carrying every spec column."""
    insert_calculation(database_path, "subtract", 9, 4, 5)

    rows = fetch_calculations(database_path)

    assert len(rows) == 1
    assert isinstance(rows[0], dict)
    assert set(rows[0]) == EXPECTED_COLUMNS


def test_fetch_calculations_round_trips_values(database_path):
    """Operands and result survive the round trip as floats."""
    insert_calculation(database_path, "divide", 9, 4, 2.25)

    stored = fetch_calculations(database_path)[0]

    assert stored["op"] == "divide"
    assert stored["a"] == pytest.approx(9.0)
    assert stored["b"] == pytest.approx(4.0)
    assert stored["result"] == pytest.approx(2.25)
    assert stored["created_at"] is not None


def test_fetch_calculations_orders_newest_first(database_path):
    """Rows are returned by descending id so the newest leads."""
    insert_calculation(database_path, "add", 1, 1, 2)
    insert_calculation(database_path, "add", 2, 2, 4)
    newest_id = insert_calculation(database_path, "add", 3, 3, 6)

    returned_ids = [row["id"] for row in fetch_calculations(database_path)]

    assert returned_ids[0] == newest_id
    assert returned_ids == sorted(returned_ids, reverse=True)


def test_fetch_calculations_returns_empty_list_when_no_rows(database_path):
    """An initialised but unused database yields no calculations."""
    assert fetch_calculations(database_path) == []


def test_get_database_path_reads_flask_config(tmp_path):
    """The query path comes from config, not a hard-coded literal."""
    configured_path = str(tmp_path / "configured.db")
    app = create_app({"DATABASE": configured_path})

    with app.app_context():
        assert get_database_path() == configured_path


def test_get_database_path_drives_storage(tmp_path):
    """Rows land in the file named by the app's DATABASE config value."""
    configured_path = tmp_path / "configured.db"
    app = create_app({"DATABASE": str(configured_path)})

    with app.app_context():
        path = get_database_path()
        init_db(path)
        insert_calculation(path, "add", 2, 3, 5)

    assert configured_path.exists()
    assert fetch_calculations(configured_path)[0]["result"] == pytest.approx(5.0)
