"""SQLite persistence for calculation history.

All database access is centralized here; each function has a single
responsibility.
"""

import sqlite3

DATABASE_PATH = "calculator.db"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS calculations (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    op         TEXT NOT NULL,
    a          REAL NOT NULL,
    b          REAL NOT NULL,
    result     REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

INSERT_SQL = """
INSERT INTO calculations (op, a, b, result)
VALUES (?, ?, ?, ?);
"""

SELECT_HISTORY_SQL = """
SELECT id, op, a, b, result, created_at
FROM calculations
ORDER BY created_at DESC, id DESC;
"""


def get_connection(database_path=DATABASE_PATH):
    """Open a SQLite connection with row access by column name."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(database_path=DATABASE_PATH):
    """Create the calculations table if it does not already exist."""
    with get_connection(database_path) as connection:
        connection.execute(CREATE_TABLE_SQL)


def insert_calculation(op, a, b, result, database_path=DATABASE_PATH):
    """Insert one calculation and return its new row id."""
    with get_connection(database_path) as connection:
        cursor = connection.execute(INSERT_SQL, (op, a, b, result))
        return cursor.lastrowid


def get_history(database_path=DATABASE_PATH):
    """Return all calculations as dicts, newest first."""
    with get_connection(database_path) as connection:
        rows = connection.execute(SELECT_HISTORY_SQL).fetchall()
    return [dict(row) for row in rows]
