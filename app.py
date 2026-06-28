import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)

DEFAULT_DATABASE = "calculator.db"
VALID_OPS = {"add", "subtract", "multiply", "divide"}


def get_database_path():
    """Return the active database path from app config or the default."""
    return app.config.get("DATABASE", DEFAULT_DATABASE)


def get_db():
    """Open a database connection for the current app context, reusing it if already open."""
    if "db" not in g:
        g.db = sqlite3.connect(get_database_path())
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    """Close the database connection at the end of the app context."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the calculations table if it does not already exist."""
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS calculations (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            op         TEXT NOT NULL,
            a          REAL NOT NULL,
            b          REAL NOT NULL,
            result     REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()


def calculate(op, a, b):
    """
    Perform the arithmetic operation and return a float result.

    Raises ValueError for unknown operations.
    Raises ZeroDivisionError when dividing by zero.
    """
    if op == "add":
        return float(a + b)
    if op == "subtract":
        return float(a - b)
    if op == "multiply":
        return float(a * b)
    if op == "divide":
        if b == 0:
            raise ZeroDivisionError("division by zero")
        return float(a / b)
    raise ValueError(f"Unknown operation: {op!r}")


@app.before_request
def ensure_db():
    """Initialise the database schema before the first request."""
    init_db()


@app.route("/calculate", methods=["POST"])
def route_calculate():
    """Accept a calculation request, persist it, and return the result."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    missing = [field for field in ("op", "a", "b") if field not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    op = data["op"]
    if op not in VALID_OPS:
        return jsonify({"error": f"Invalid operation: {op!r}"}), 400

    try:
        a = float(data["a"])
        b = float(data["b"])
    except (TypeError, ValueError):
        return jsonify({"error": "Fields 'a' and 'b' must be numbers"}), 400

    try:
        result = calculate(op, a, b)
    except ZeroDivisionError:
        return jsonify({"error": "division by zero"}), 400

    db = get_db()
    db.execute(
        "INSERT INTO calculations (op, a, b, result) VALUES (?, ?, ?, ?)",
        (op, a, b, result),
    )
    db.commit()

    return jsonify({"result": result})


@app.route("/history", methods=["GET"])
def route_history():
    """Return all past calculations ordered newest first."""
    db = get_db()
    rows = db.execute(
        "SELECT id, op, a, b, result, created_at FROM calculations ORDER BY id DESC"
    ).fetchall()
    records = [
        {
            "id": row["id"],
            "op": row["op"],
            "a": row["a"],
            "b": row["b"],
            "result": row["result"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]
    return jsonify(records)


@app.route("/", methods=["GET"])
def route_index():
    """Serve the calculator HTML page."""
    return render_template("index.html")


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
