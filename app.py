"""Flask application for the calculator app.

Thin HTTP layer that delegates arithmetic to ``calculator`` and
persistence to ``db``.
"""

from flask import Flask, jsonify, render_template, request

import db
from calculator import OPERATIONS, calculate

HTTP_BAD_REQUEST = 400
VALID_OPS = set(OPERATIONS.keys())
DIVISION_BY_ZERO_MESSAGE = "division by zero"


def _parse_calculate_request(payload):
    """Validate a /calculate payload.

    Returns (op, a, b) on success. Raises ValueError with a
    human-readable message on any validation failure.
    """
    if not isinstance(payload, dict):
        raise ValueError("request body must be a JSON object")

    op = payload.get("op")
    if op not in VALID_OPS:
        raise ValueError(f"invalid operation: {op}")

    try:
        a = float(payload["a"])
        b = float(payload["b"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("'a' and 'b' must be numbers")

    return op, a, b


def create_app(database_path=db.DATABASE_PATH):
    """Build and configure the Flask application."""
    app = Flask(__name__)
    app.config["DATABASE_PATH"] = database_path
    db.init_db(database_path)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/calculate", methods=["POST"])
    def calculate_route():
        payload = request.get_json(silent=True)
        try:
            op, a, b = _parse_calculate_request(payload)
        except ValueError as error:
            return jsonify({"error": str(error)}), HTTP_BAD_REQUEST

        try:
            result = calculate(op, a, b)
        except ZeroDivisionError:
            return jsonify({"error": DIVISION_BY_ZERO_MESSAGE}), HTTP_BAD_REQUEST

        db.insert_calculation(op, a, b, result, app.config["DATABASE_PATH"])
        return jsonify({"result": result})

    @app.route("/history")
    def history_route():
        return jsonify(db.get_history(app.config["DATABASE_PATH"]))

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
