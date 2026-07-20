"""Tests for the Flask application factory."""

from flask import Flask

from calculator.app import create_app


def test_create_app_returns_flask_instance():
    """The factory produces a real Flask application object."""
    app = create_app()

    assert isinstance(app, Flask)


def test_create_app_returns_distinct_instances():
    """Each call builds a fresh app so tests cannot leak configuration."""
    first_app = create_app()
    second_app = create_app()

    assert first_app is not second_app


def test_create_app_sets_default_database_path():
    """A DATABASE path is configured so later layers can read it."""
    app = create_app()

    assert app.config["DATABASE"].endswith("calculator.db")


def test_create_app_applies_config_overrides():
    """Caller-supplied config wins over the defaults."""
    app = create_app({"DATABASE": "/tmp/override.db"})

    assert app.config["DATABASE"] == "/tmp/override.db"


def test_unknown_route_returns_404():
    """The app handles requests and reports unknown paths as 404."""
    client = create_app().test_client()

    response = client.get("/nonexistent")

    assert response.status_code == 404
