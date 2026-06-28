"""Tests for the calculator Flask application."""

import os
import pytest

import app as app_module
from app import app, init_db


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def client(tmp_path):
    """Yield a Flask test client backed by an isolated temporary database."""
    db_path = str(tmp_path / "test_calculator.db")
    app.config["DATABASE"] = db_path
    app.config["TESTING"] = True

    with app.app_context():
        init_db()

    yield app.test_client()

    # Teardown: remove the temp database file.
    if os.path.exists(db_path):
        os.remove(db_path)

    # Reset DATABASE config so other tests are not affected.
    app.config.pop("DATABASE", None)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def post_calculate(client, payload):
    return client.post(
        "/calculate",
        json=payload,
        content_type="application/json",
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_index_returns_html(client):
    """GET / returns 200 with an HTML content type."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.content_type


def test_add(client):
    response = post_calculate(client, {"op": "add", "a": 2, "b": 3})
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


def test_subtract(client):
    response = post_calculate(client, {"op": "subtract", "a": 10, "b": 4})
    assert response.status_code == 200
    assert response.get_json() == {"result": 6.0}


def test_multiply(client):
    response = post_calculate(client, {"op": "multiply", "a": 3, "b": 4})
    assert response.status_code == 200
    assert response.get_json() == {"result": 12.0}


def test_divide(client):
    response = post_calculate(client, {"op": "divide", "a": 10, "b": 2})
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


def test_divide_by_zero(client):
    response = post_calculate(client, {"op": "divide", "a": 5, "b": 0})
    assert response.status_code == 400
    assert response.get_json() == {"error": "division by zero"}


def test_invalid_op(client):
    response = post_calculate(client, {"op": "modulo", "a": 5, "b": 2})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_history_empty(client):
    """GET /history on a fresh database returns an empty list."""
    response = client.get("/history")
    assert response.status_code == 200
    assert response.get_json() == []


def test_history_after_calculation(client):
    """After one calculation, /history contains that entry with all fields."""
    post_calculate(client, {"op": "add", "a": 2, "b": 3})
    response = client.get("/history")
    assert response.status_code == 200

    rows = response.get_json()
    assert len(rows) == 1

    row = rows[0]
    assert row["op"] == "add"
    assert row["a"] == 2.0
    assert row["b"] == 3.0
    assert row["result"] == 5.0
    assert "id" in row
    assert "created_at" in row


def test_history_newest_first(client):
    """GET /history returns calculations with the highest id first."""
    post_calculate(client, {"op": "add", "a": 1, "b": 1})
    post_calculate(client, {"op": "multiply", "a": 3, "b": 3})

    response = client.get("/history")
    rows = response.get_json()

    assert len(rows) == 2
    assert rows[0]["id"] > rows[1]["id"]
    assert rows[0]["op"] == "multiply"
    assert rows[1]["op"] == "add"


def test_missing_fields(client):
    """POST /calculate with a missing field returns 400."""
    response = post_calculate(client, {"op": "add", "a": 5})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_result_is_stored(client):
    """The record stored in history matches the posted calculation exactly."""
    post_calculate(client, {"op": "divide", "a": 9, "b": 3})
    rows = client.get("/history").get_json()

    assert len(rows) == 1
    row = rows[0]
    assert row["op"] == "divide"
    assert row["a"] == 9.0
    assert row["b"] == 3.0
    assert row["result"] == 3.0
