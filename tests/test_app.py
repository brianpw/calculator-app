"""Integration tests for Flask routes using an in-memory SQLite database."""

import pytest

import app as application
import db as database


@pytest.fixture()
def client(tmp_path):
    """Configure the app with a temp-file DB, init schema, yield test client."""
    db_path = str(tmp_path / "test_calculator.db")
    application.app.config["DATABASE"] = db_path
    application.app.config["TESTING"] = True

    with application.app.app_context():
        database.init_db(database._open_connection(db_path))

    with application.app.test_client() as test_client:
        yield test_client

    # Reset DATABASE to default so other test sessions are unaffected
    application.app.config["DATABASE"] = database.DATABASE


# ---------------------------------------------------------------------------
# GET /
# ---------------------------------------------------------------------------


def test_index_returns_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.content_type


# ---------------------------------------------------------------------------
# POST /calculate — happy-path
# ---------------------------------------------------------------------------


def test_calculate_add(client):
    response = client.post("/calculate", json={"op": "add", "a": 2, "b": 3})
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


def test_calculate_subtract(client):
    response = client.post("/calculate", json={"op": "subtract", "a": 10, "b": 4})
    assert response.status_code == 200
    assert response.get_json() == {"result": 6.0}


def test_calculate_multiply(client):
    response = client.post("/calculate", json={"op": "multiply", "a": 3, "b": 4})
    assert response.status_code == 200
    assert response.get_json() == {"result": 12.0}


def test_calculate_divide(client):
    response = client.post("/calculate", json={"op": "divide", "a": 10, "b": 2})
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


# ---------------------------------------------------------------------------
# POST /calculate — error cases
# ---------------------------------------------------------------------------


def test_calculate_divide_by_zero(client):
    response = client.post("/calculate", json={"op": "divide", "a": 5, "b": 0})
    assert response.status_code == 400
    assert response.get_json() == {"error": "division by zero"}


def test_calculate_unknown_op(client):
    response = client.post("/calculate", json={"op": "power", "a": 2, "b": 3})
    assert response.status_code == 400
    assert response.get_json() == {"error": "unknown operation"}


def test_calculate_missing_fields(client):
    response = client.post("/calculate", json={})
    assert response.status_code == 400


# ---------------------------------------------------------------------------
# GET /history
# ---------------------------------------------------------------------------


def test_history_empty(client):
    response = client.get("/history")
    assert response.status_code == 200
    assert response.get_json() == []


def test_history_after_calculations(client):
    client.post("/calculate", json={"op": "add", "a": 1, "b": 2})
    client.post("/calculate", json={"op": "multiply", "a": 3, "b": 4})

    response = client.get("/history")
    assert response.status_code == 200

    items = response.get_json()
    assert len(items) == 2


def test_history_newest_first(client):
    client.post("/calculate", json={"op": "add", "a": 1, "b": 1})
    client.post("/calculate", json={"op": "subtract", "a": 9, "b": 3})

    items = client.get("/history").get_json()
    # The subtract was posted second, so it has a higher id and comes first
    assert items[0]["op"] == "subtract"
    assert items[1]["op"] == "add"


def test_history_fields(client):
    client.post("/calculate", json={"op": "divide", "a": 8, "b": 2})

    items = client.get("/history").get_json()
    assert len(items) == 1

    row = items[0]
    for key in ("id", "op", "a", "b", "result", "created_at"):
        assert key in row, f"key '{key}' missing from history response"


def test_calculate_stores_result(client):
    before = len(client.get("/history").get_json())
    client.post("/calculate", json={"op": "add", "a": 5, "b": 5})
    after = len(client.get("/history").get_json())

    assert after == before + 1
