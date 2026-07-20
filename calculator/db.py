"""SQLite persistence layer for stored calculations.

Every function takes the database file path explicitly so the module stays
usable outside a request context (tests, scripts). Code running inside a
request obtains that path from Flask config via :func:`get_database_path`,
which keeps the location configurable rather than baked into the queries.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Union

from flask import current_app

# Path-like values accepted by every function in this module.
DatabasePath = Union[str, Path]

# Flask config key holding the on-disk location of the SQLite database.
DATABASE_CONFIG_KEY = "DATABASE"

CREATE_CALCULATIONS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS calculations (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    op         TEXT NOT NULL,
    a          REAL NOT NULL,
    b          REAL NOT NULL,
    result     REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

INSERT_CALCULATION_SQL = """
INSERT INTO calculations (op, a, b, result) VALUES (?, ?, ?, ?)
"""

# Newest first: id is monotonically increasing, so it orders rows created
# within the same second that share an identical created_at timestamp.
SELECT_CALCULATIONS_SQL = """
SELECT id, op, a, b, result, created_at
FROM calculations
ORDER BY id DESC
"""


def get_database_path() -> str:
    """
    Read the configured SQLite file path from the active Flask app.

    Returns:
    str: The value of the DATABASE config key.

    Raises:
    RuntimeError: If called outside an application context.
    KeyError: If the application has no DATABASE key configured.
    """
    return current_app.config[DATABASE_CONFIG_KEY]


@contextmanager
def _connect(path: DatabasePath) -> Iterator[sqlite3.Connection]:
    """
    Open a connection, commit on success, and always close it.

    Closing matters beyond tidiness: on Windows an open handle blocks
    deletion of the file, which would break temporary-database tests.

    Parameters:
    path (DatabasePath): Location of the SQLite database file.

    Yields:
    sqlite3.Connection: A connection with sqlite3.Row as its row factory.

    Raises:
    sqlite3.Error: Propagated after the transaction is rolled back.
    """
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db(path: DatabasePath) -> None:
    """
    Create the calculations table if it does not already exist.

    Safe to call repeatedly against the same file.

    Parameters:
    path (DatabasePath): Location of the SQLite database file.
    """
    with _connect(path) as connection:
        connection.execute(CREATE_CALCULATIONS_TABLE_SQL)


def insert_calculation(
    path: DatabasePath,
    op: str,
    a: float,
    b: float,
    result: float,
) -> int:
    """
    Store one calculation and report the id assigned to it.

    Parameters:
    path (DatabasePath): Location of the SQLite database file.
    op (str): Name of the operation performed.
    a (float): Left operand.
    b (float): Right operand.
    result (float): Value produced by the operation.

    Returns:
    int: Primary key of the newly inserted row.
    """
    with _connect(path) as connection:
        cursor = connection.execute(
            INSERT_CALCULATION_SQL, (op, float(a), float(b), float(result))
        )
        return int(cursor.lastrowid)


def fetch_calculations(path: DatabasePath) -> List[Dict[str, Any]]:
    """
    Return every stored calculation, newest first.

    Parameters:
    path (DatabasePath): Location of the SQLite database file.

    Returns:
    List[Dict[str, Any]]: One dict per row with the keys id, op, a, b,
        result and created_at. Empty when nothing has been stored.
    """
    with _connect(path) as connection:
        rows = connection.execute(SELECT_CALCULATIONS_SQL).fetchall()
        return [dict(row) for row in rows]
