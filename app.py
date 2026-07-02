"""Main Flask application — routes and application lifecycle."""

import sqlite3

from flask import Flask, g, jsonify, render_template, request

import db as database
from calculator import calculate

app = Flask(__name__)
app.config.setdefault("DATABASE", database.DATABASE)


# ---------------------------------------------------------------------------
# Database lifecycle
# ---------------------------------------------------------------------------


def get_db() -> sqlite3.Connection:
    """Return the request-scoped database connection."""
    return database.get_db(g, app.config["DATABASE"])


@app.teardown_appcontext
def close_db(error: BaseException | None) -> None:  # noqa: ARG001
    """Close the database connection at the end of each request context."""
    sqlite_db = g.pop("sqlite_db", None)
    if sqlite_db is not None:
        sqlite_db.close()


@app.before_request
def ensure_schema() -> None:
    """Initialise the schema on the first request if needed."""
    database.init_db(get_db())


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/")
def index():
    """Serve the calculator HTML page."""
    return render_template("index.html")


@app.post("/calculate")
def calculate_route():
    """Perform a calculation, persist the result, and return it as JSON."""
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "request body must be JSON"}), 400

    missing = [field for field in ("op", "a", "b") if field not in payload]
    if missing:
        return jsonify({"error": f"missing fields: {', '.join(missing)}"}), 400

    op = payload["op"]
    try:
        a = float(payload["a"])
        b = float(payload["b"])
    except (TypeError, ValueError):
        return jsonify({"error": "a and b must be numbers"}), 400

    try:
        result = calculate(op, a, b)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    database.insert_calculation(get_db(), op, a, b, result)
    return jsonify({"result": result})


@app.get("/history")
def history_route():
    """Return all past calculations as a JSON array, newest first."""
    rows = database.get_history(get_db())
    return jsonify(rows)


# ---------------------------------------------------------------------------
# Dev server entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
