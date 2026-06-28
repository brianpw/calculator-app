import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)

DATABASE = "calculator.db"

ALLOWED_OPS = {"add", "subtract", "multiply", "divide"}


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    """Return the per-request database connection, opening it if needed."""
    if "db" not in g:
        # No detect_types — created_at is returned as a plain string, which is
        # exactly what the JSON API needs.
        g.db = sqlite3.connect(app.config.get("DATABASE", DATABASE))
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def teardown_db(exception):
    """Close the database connection at the end of each request context."""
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


# Initialise the database when the module is loaded.
with app.app_context():
    init_db()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/")
def index():
    """Serve the calculator HTML page."""
    return render_template("index.html")


@app.post("/calculate")
def calculate():
    """Perform a calculation, persist it, and return the result."""
    body = request.get_json(silent=True)

    if not body:
        return jsonify({"error": "request body must be JSON"}), 400

    missing = [field for field in ("op", "a", "b") if field not in body]
    if missing:
        return jsonify({"error": f"missing fields: {', '.join(missing)}"}), 400

    op = body["op"]
    if op not in ALLOWED_OPS:
        return jsonify({"error": f"invalid op '{op}'; must be one of {sorted(ALLOWED_OPS)}"}), 400

    try:
        a = float(body["a"])
        b = float(body["b"])
    except (TypeError, ValueError):
        return jsonify({"error": "a and b must be numbers"}), 400

    result = _compute(op, a, b)
    if result is None:
        return jsonify({"error": "division by zero"}), 400

    db = get_db()
    db.execute(
        "INSERT INTO calculations (op, a, b, result) VALUES (?, ?, ?, ?)",
        (op, a, b, result),
    )
    db.commit()

    return jsonify({"result": result})


@app.get("/history")
def history():
    """Return all past calculations, newest first."""
    db = get_db()
    rows = db.execute(
        "SELECT id, op, a, b, result, created_at FROM calculations ORDER BY id DESC"
    ).fetchall()
    return jsonify([dict(row) for row in rows])


# ---------------------------------------------------------------------------
# Pure computation helper
# ---------------------------------------------------------------------------

def _compute(op: str, a: float, b: float) -> float | None:
    """Return the result of applying op to a and b, or None on divide-by-zero."""
    if op == "add":
        return a + b
    if op == "subtract":
        return a - b
    if op == "multiply":
        return a * b
    if op == "divide":
        if b == 0:
            return None
        return a / b
    raise ValueError(f"unknown op: {op}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
