"""Flask application factory and entry point for the calculator app."""

from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from flask import Flask, Response, jsonify, render_template, request

from calculator.db import (
    fetch_calculations,
    get_database_path,
    init_db,
    insert_calculation,
)
from calculator.operations import (
    OPERATION_NAMES,
    DivisionByZeroError,
    UnknownOperationError,
    apply_operation,
)

# Default on-disk location of the SQLite database, resolved relative to the
# project root so the app behaves the same regardless of the working directory.
DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent.parent / "calculator.db"

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000

BAD_REQUEST = 400

# Fields every POST /calculate body must carry.
REQUIRED_FIELDS = ("op", "a", "b")


class InvalidRequestError(ValueError):
    """Raised when a request body is missing fields or malformed."""


def create_app(config: Optional[Dict[str, Any]] = None) -> Flask:
    """
    Build and configure the calculator Flask application.

    Parameters:
    config (Optional[Dict[str, Any]]): Configuration overrides applied on top
        of the defaults. Tests use this to point DATABASE at a temporary file.

    Returns:
    Flask: A configured application instance with its routes registered.

    Example:
    >>> create_app({"DATABASE": "/tmp/test.db"}).config["DATABASE"]
    '/tmp/test.db'
    """
    app = Flask(__name__)
    app.config["DATABASE"] = str(DEFAULT_DATABASE_PATH)

    if config:
        app.config.update(config)

    register_routes(app)

    return app


def register_routes(app: Flask) -> None:
    """
    Attach the calculator's HTTP endpoints to an application.

    Parameters:
    app (Flask): The application to register routes on.
    """

    @app.get("/")
    def index() -> str:
        """Serve the single-page calculator UI.

        The operation list is passed from OPERATIONS rather than hard-coded
        in the template, so the dropdown cannot drift from the operations
        the API actually accepts.
        """
        return render_template("index.html", operation_names=OPERATION_NAMES)

    @app.post("/calculate")
    def calculate() -> Tuple[Response, int]:
        """Perform a calculation, store it, and return the result."""
        try:
            op, a, b = read_calculation_request()
            result = apply_operation(op, a, b)
        except (
            InvalidRequestError,
            UnknownOperationError,
            DivisionByZeroError,
        ) as error:
            return jsonify({"error": str(error)}), BAD_REQUEST

        database_path = prepared_database_path()
        insert_calculation(database_path, op, a, b, result)

        return jsonify({"result": result}), 200

    @app.get("/history")
    def history() -> Tuple[Response, int]:
        """Return every stored calculation as a JSON array, newest first."""
        calculations = fetch_calculations(prepared_database_path())

        return jsonify(calculations), 200


def prepared_database_path() -> str:
    """
    Resolve the configured database path and ensure its schema exists.

    Initialising here rather than in create_app keeps the factory free of
    filesystem side effects, so merely building an app in a test does not
    create a database file. init_db is idempotent, making the repeated call
    safe.

    Returns:
    str: Path to a database file whose calculations table is ready to use.
    """
    database_path = get_database_path()
    init_db(database_path)
    return database_path


def read_calculation_request() -> Tuple[str, float, float]:
    """
    Extract and validate the operation and operands from the request body.

    Returns:
    Tuple[str, float, float]: The operation name and both operands.

    Raises:
    InvalidRequestError: If the body is not a JSON object, a required field
        is missing, or an operand is not a number.
    """
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise InvalidRequestError("request body must be a JSON object")

    missing = [field for field in REQUIRED_FIELDS if field not in payload]
    if missing:
        raise InvalidRequestError(f"missing field: {', '.join(missing)}")

    return (
        coerce_operation_name(payload["op"]),
        coerce_operand("a", payload["a"]),
        coerce_operand("b", payload["b"]),
    )


def coerce_operation_name(value: Any) -> str:
    """
    Validate that an operation name is a string.

    Parameters:
    value (Any): The raw op value from the request body.

    Returns:
    str: The operation name.

    Raises:
    InvalidRequestError: If the value is not a string.
    """
    if not isinstance(value, str):
        raise InvalidRequestError("field 'op' must be a string")
    return value


def coerce_operand(name: str, value: Any) -> float:
    """
    Validate that an operand is numeric and return it as a float.

    Booleans are rejected: Python treats them as ints, but a client sending
    true for an operand is far more likely a mistake than an intent to
    calculate with 1.

    Parameters:
    name (str): Field name, used in the error message.
    value (Any): The raw operand from the request body.

    Returns:
    float: The operand as a float.

    Raises:
    InvalidRequestError: If the value is not an int or float.

    Example:
    >>> coerce_operand("a", 3)
    3.0
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidRequestError(f"field {name!r} must be a number")
    return float(value)


def main() -> None:
    """Run the development server."""
    create_app().run(host=DEFAULT_HOST, port=DEFAULT_PORT)


if __name__ == "__main__":
    main()
