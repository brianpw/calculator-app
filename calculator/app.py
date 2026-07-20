"""Flask application factory and entry point for the calculator app."""

from pathlib import Path
from typing import Any, Dict, Optional

from flask import Flask

# Default on-disk location of the SQLite database, resolved relative to the
# project root so the app behaves the same regardless of the working directory.
DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent.parent / "calculator.db"

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000


def create_app(config: Optional[Dict[str, Any]] = None) -> Flask:
    """
    Build and configure the calculator Flask application.

    Parameters:
    config (Optional[Dict[str, Any]]): Configuration overrides applied on top
        of the defaults. Tests use this to point DATABASE at a temporary file.

    Returns:
    Flask: A configured application instance with no routes registered yet.

    Example:
    >>> create_app({"DATABASE": "/tmp/test.db"}).config["DATABASE"]
    '/tmp/test.db'
    """
    app = Flask(__name__)
    app.config["DATABASE"] = str(DEFAULT_DATABASE_PATH)

    if config:
        app.config.update(config)

    return app


def main() -> None:
    """Run the development server."""
    create_app().run(host=DEFAULT_HOST, port=DEFAULT_PORT)


if __name__ == "__main__":
    main()
