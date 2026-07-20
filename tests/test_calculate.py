"""Tests for the POST /calculate endpoint."""

import pytest

from calculator.app import create_app
from calculator.db import fetch_calculations
from calculator.operations import DIVISION_BY_ZERO_MESSAGE, OPERATION_NAMES

BAD_REQUEST = 400


@pytest.fixture
def database_path(tmp_path):
    """Provide a path to a temporary, per-test database file."""
    return tmp_path / "calculator.db"


@pytest.fixture
def client(database_path):
    """Provide a test client backed by the temporary database."""
    app = create_app({"DATABASE": str(database_path), "TESTING": True})
    return app.test_client()


def post_calculation(client, payload):
    """Send a calculation request and return the response."""
    return client.post("/calculate", json=payload)


def test_calculate_add_returns_sum(client):
    """The documented example returns 200 and the expected result."""
    response = post_calculation(client, {"op": "add", "a": 2, "b": 3})

    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


# One case per supported operation. test_calculate_covers_all_declared_
# operations asserts this list stays in step with OPERATION_NAMES.
OPERATION_CASES = [
    ("add", 2, 3, 5.0),
    ("subtract", 9, 4, 5.0),
    ("multiply", 6, 7, 42.0),
    ("divide", 9, 4, 2.25),
]


@pytest.mark.parametrize(("op", "a", "b", "expected"), OPERATION_CASES)
def test_calculate_supports_every_operation(client, op, a, b, expected):
    """Each supported operation returns its correct arithmetic result."""
    response = post_calculation(client, {"op": op, "a": a, "b": b})

    assert response.status_code == 200
    assert response.get_json()["result"] == pytest.approx(expected)


def test_calculate_covers_all_declared_operations():
    """The parametrised cases above exercise every declared operation.

    Adding an operation without a case here fails rather than shipping
    untested arithmetic.
    """
    covered_operations = {case[0] for case in OPERATION_CASES}

    assert covered_operations == set(OPERATION_NAMES)
    assert set(OPERATION_NAMES) == {"add", "subtract", "multiply", "divide"}


def test_calculate_divide_by_zero_returns_400(client):
    """Dividing by zero reports the spec's exact error message."""
    response = post_calculation(client, {"op": "divide", "a": 1, "b": 0})

    assert response.status_code == BAD_REQUEST
    assert response.get_json() == {"error": DIVISION_BY_ZERO_MESSAGE}


def test_calculate_unknown_operation_returns_400(client):
    """An unrecognised op is rejected rather than silently ignored."""
    response = post_calculation(client, {"op": "modulo", "a": 7, "b": 3})

    assert response.status_code == BAD_REQUEST
    assert "error" in response.get_json()


@pytest.mark.parametrize("missing_field", ["op", "a", "b"])
def test_calculate_missing_field_returns_400(client, missing_field):
    """Omitting any required field is rejected."""
    payload = {"op": "add", "a": 2, "b": 3}
    del payload[missing_field]

    response = post_calculation(client, payload)

    assert response.status_code == BAD_REQUEST
    assert "error" in response.get_json()


@pytest.mark.parametrize(
    "payload",
    [
        {"op": "add", "a": "two", "b": 3},
        {"op": "add", "a": 2, "b": None},
        {"op": "add", "a": True, "b": 3},
        {"op": 5, "a": 2, "b": 3},
    ],
)
def test_calculate_non_numeric_operand_returns_400(client, payload):
    """Operands that are not numbers are rejected."""
    response = post_calculation(client, payload)

    assert response.status_code == BAD_REQUEST
    assert "error" in response.get_json()


def test_calculate_with_non_json_body_returns_400(client):
    """A body that is not a JSON object is rejected, not a 500."""
    response = client.post(
        "/calculate", data="not json", content_type="text/plain"
    )

    assert response.status_code == BAD_REQUEST
    assert "error" in response.get_json()


def test_calculate_stores_exactly_one_row(client, database_path):
    """A successful calculation is persisted once."""
    post_calculation(client, {"op": "add", "a": 2, "b": 3})

    stored = fetch_calculations(database_path)

    assert len(stored) == 1
    assert stored[0]["op"] == "add"
    assert stored[0]["a"] == pytest.approx(2.0)
    assert stored[0]["b"] == pytest.approx(3.0)
    assert stored[0]["result"] == pytest.approx(5.0)


def test_calculate_rejected_request_stores_nothing(client, database_path):
    """A 400 response leaves the calculations table untouched."""
    post_calculation(client, {"op": "add", "a": 1, "b": 1})
    post_calculation(client, {"op": "divide", "a": 1, "b": 0})
    post_calculation(client, {"op": "modulo", "a": 7, "b": 3})
    post_calculation(client, {"op": "add", "a": "x", "b": 3})

    assert len(fetch_calculations(database_path)) == 1
