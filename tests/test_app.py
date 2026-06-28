"""
Tests for the calculator Flask application.

Each test receives a fresh in-memory SQLite database via the `client`
fixture so tests are fully isolated from one another.
"""

import os
import tempfile

import pytest

import app as app_module
from app import app, calculate


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def client(tmp_path):
    """
    Yield a Flask test client backed by a temporary SQLite file.

    A new database is created for each test and removed afterwards.
    """
    db_path = str(tmp_path / "test_calculator.db")
    app.config["DATABASE"] = db_path
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        with app.app_context():
            app_module.init_db()
        yield test_client

    # Cleanup: remove the temporary database file
    if os.path.exists(db_path):
        os.remove(db_path)


# ---------------------------------------------------------------------------
# Unit tests for the pure calculate() function
# ---------------------------------------------------------------------------


def test_calculate_add():
    assert calculate("add", 2, 3) == 5.0


def test_calculate_subtract():
    assert calculate("subtract", 10, 4) == 6.0


def test_calculate_multiply():
    assert calculate("multiply", 3, 7) == 21.0


def test_calculate_divide():
    assert calculate("divide", 10, 2) == 5.0


def test_calculate_divide_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        calculate("divide", 5, 0)


def test_calculate_unknown_op_raises():
    with pytest.raises(ValueError):
        calculate("modulo", 5, 3)


# ---------------------------------------------------------------------------
# Integration tests via the Flask test client
# ---------------------------------------------------------------------------


def test_add(client):
    response = client.post("/calculate", json={"op": "add", "a": 2, "b": 3})
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


def test_subtract(client):
    response = client.post("/calculate", json={"op": "subtract", "a": 10, "b": 4})
    assert response.status_code == 200
    assert response.get_json() == {"result": 6.0}


def test_multiply(client):
    response = client.post("/calculate", json={"op": "multiply", "a": 3, "b": 7})
    assert response.status_code == 200
    assert response.get_json() == {"result": 21.0}


def test_divide(client):
    response = client.post("/calculate", json={"op": "divide", "a": 10, "b": 2})
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


def test_divide_by_zero(client):
    response = client.post("/calculate", json={"op": "divide", "a": 5, "b": 0})
    assert response.status_code == 400
    assert response.get_json() == {"error": "division by zero"}


def test_history_empty(client):
    response = client.get("/history")
    assert response.status_code == 200
    assert response.get_json() == []


def test_history_after_calculations(client):
    client.post("/calculate", json={"op": "add", "a": 1, "b": 2})
    client.post("/calculate", json={"op": "multiply", "a": 4, "b": 5})

    response = client.get("/history")
    assert response.status_code == 200
    records = response.get_json()
    assert len(records) == 2
    # Newest-first: the multiply result should be first
    assert records[0]["op"] == "multiply"
    assert records[1]["op"] == "add"


def test_history_fields(client):
    client.post("/calculate", json={"op": "add", "a": 2, "b": 3})

    response = client.get("/history")
    record = response.get_json()[0]

    for field in ("id", "op", "a", "b", "result", "created_at"):
        assert field in record, f"Missing field: {field!r}"


def test_index_page(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.data.decode()
    assert "<form" in html
    assert "calculate" in html.lower()


def test_missing_fields(client):
    response = client.post("/calculate", json={"op": "add", "a": 5})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_invalid_op(client):
    response = client.post("/calculate", json={"op": "modulo", "a": 5, "b": 3})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_negative_numbers(client):
    response = client.post("/calculate", json={"op": "add", "a": -3, "b": -7})
    assert response.status_code == 200
    assert response.get_json() == {"result": -10.0}


def test_float_inputs(client):
    response = client.post("/calculate", json={"op": "add", "a": 1.5, "b": 2.5})
    assert response.status_code == 200
    assert response.get_json() == {"result": 4.0}
