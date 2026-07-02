"""Database interaction — connection management, schema init, insert, and query."""

import sqlite3

DATABASE = "calculator.db"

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
INSERT INTO calculations (op, a, b, result) VALUES (?, ?, ?, ?)
"""

HISTORY_SQL = """
SELECT id, op, a, b, result, created_at
FROM calculations
ORDER BY id DESC
"""


def get_db(g, database_path: str = DATABASE) -> sqlite3.Connection:
    """Return the open SQLite connection for the current request context.

    The connection is created on first call and cached on Flask's ``g``
    object so it is reused within a single request and closed at teardown.

    Args:
        g: Flask's application-context global ``g``.
        database_path: Path passed to ``sqlite3.connect``; use ``":memory:"``
            in tests.

    Returns:
        An open :class:`sqlite3.Connection` with ``row_factory`` set to
        :class:`sqlite3.Row`.
    """
    if not hasattr(g, "sqlite_db"):
        g.sqlite_db = _open_connection(database_path)
    return g.sqlite_db


def _open_connection(database_path: str) -> sqlite3.Connection:
    """Open a new SQLite connection with the Row row factory."""
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db: sqlite3.Connection) -> None:
    """Create the calculations table if it does not already exist.

    Args:
        db: An open SQLite connection.
    """
    db.execute(CREATE_TABLE_SQL)
    db.commit()


def insert_calculation(
    db: sqlite3.Connection,
    op: str,
    a: float,
    b: float,
    result: float,
) -> int:
    """Insert a calculation row and return its new row id.

    Args:
        db: An open SQLite connection.
        op: The operation name (e.g. ``"add"``).
        a: Left-hand operand.
        b: Right-hand operand.
        result: Computed result.

    Returns:
        The ``lastrowid`` (integer ≥ 1) of the inserted row.
    """
    cursor = db.execute(INSERT_SQL, (op, a, b, result))
    db.commit()
    return cursor.lastrowid


def get_history(db: sqlite3.Connection) -> list[dict]:
    """Return all calculation rows ordered newest-first.

    Args:
        db: An open SQLite connection.

    Returns:
        A list of dicts with keys ``id``, ``op``, ``a``, ``b``,
        ``result``, and ``created_at``.
    """
    cursor = db.execute(HISTORY_SQL)
    return [dict(row) for row in cursor.fetchall()]
