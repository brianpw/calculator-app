"""Tests for the Flask HTTP layer via the test client."""

import pytest


@pytest.mark.parametrize(
    "op, a, b, expected",
    [
        ("add", 2, 3, 5),
        ("subtract", 10, 4, 6),
        ("multiply", 3, 4, 12),
        ("divide", 9, 3, 3),
    ],
)
def test_calculate_returns_result(client, op, a, b, expected):
    response = client.post("/calculate", json={"op": op, "a": a, "b": b})
    assert response.status_code == 200
    assert response.get_json() == {"result": expected}


def test_calculate_divide_by_zero(client):
    response = client.post("/calculate", json={"op": "divide", "a": 1, "b": 0})
    assert response.status_code == 400
    assert response.get_json() == {"error": "division by zero"}


def test_calculate_invalid_op(client):
    response = client.post("/calculate", json={"op": "modulo", "a": 1, "b": 2})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_calculate_missing_field(client):
    response = client.post("/calculate", json={"op": "add", "a": 1})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_history_newest_first(client):
    client.post("/calculate", json={"op": "add", "a": 1, "b": 1})
    client.post("/calculate", json={"op": "multiply", "a": 2, "b": 3})

    response = client.get("/history")
    assert response.status_code == 200
    history = response.get_json()
    assert isinstance(history, list)
    assert [row["op"] for row in history] == ["multiply", "add"]


def test_index_serves_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"<form" in response.data
