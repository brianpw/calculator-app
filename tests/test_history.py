"""Tests for the GET /history endpoint."""

import pytest

from calculator.app import create_app

# Keys every calculation object in the history response must carry.
EXPECTED_KEYS = {"id", "op", "a", "b", "result", "created_at"}


@pytest.fixture
def database_path(tmp_path):
    """Provide a path to a temporary, per-test database file."""
    return tmp_path / "calculator.db"


@pytest.fixture
def client(database_path):
    """Provide a test client backed by the temporary database."""
    app = create_app({"DATABASE": str(database_path), "TESTING": True})
    return app.test_client()


def post_calculation(client, op, a, b):
    """Store one calculation and return the response."""
    return client.post("/calculate", json={"op": op, "a": a, "b": b})


def get_history(client):
    """Fetch the history endpoint and return its decoded JSON body."""
    response = client.get("/history")

    assert response.status_code == 200
    return response.get_json()


def test_history_returns_200_and_a_json_array(client):
    """The endpoint responds with a JSON list, not an object."""
    response = client.get("/history")

    assert response.status_code == 200
    assert response.is_json
    assert isinstance(response.get_json(), list)


def test_history_with_no_calculations_returns_empty_list(client):
    """An untouched database yields an empty array rather than an error."""
    assert get_history(client) == []


def test_history_after_three_calculations_returns_three_objects(client):
    """Every stored calculation appears in the response."""
    post_calculation(client, "add", 1, 2)
    post_calculation(client, "subtract", 9, 4)
    post_calculation(client, "multiply", 6, 7)

    assert len(get_history(client)) == 3


def test_history_entries_contain_expected_keys(client):
    """Each entry exposes exactly the documented fields."""
    post_calculation(client, "add", 2, 3)

    entry = get_history(client)[0]

    assert set(entry) == EXPECTED_KEYS


def test_history_entries_round_trip_the_stored_calculation(client):
    """Stored operands and result come back unchanged as numbers."""
    post_calculation(client, "divide", 9, 4)

    entry = get_history(client)[0]

    assert entry["op"] == "divide"
    assert entry["a"] == 9.0
    assert entry["b"] == 4.0
    assert entry["result"] == 2.25


def test_history_lists_most_recent_calculation_first(client):
    """The newest calculation heads the array."""
    post_calculation(client, "add", 1, 1)
    post_calculation(client, "subtract", 5, 2)
    post_calculation(client, "multiply", 3, 4)

    entries = get_history(client)

    assert entries[0]["op"] == "multiply"
    assert entries[0]["result"] == 12.0


def test_history_orders_all_entries_newest_first(client):
    """Ids descend across the whole array, not just at the head."""
    for operand in range(4):
        post_calculation(client, "add", operand, 1)

    ids = [entry["id"] for entry in get_history(client)]

    assert ids == sorted(ids, reverse=True)


def test_history_excludes_rejected_calculations(client):
    """A request that fails validation never reaches the history."""
    post_calculation(client, "add", 2, 3)
    post_calculation(client, "divide", 1, 0)
    post_calculation(client, "modulo", 7, 3)

    entries = get_history(client)

    assert len(entries) == 1
    assert entries[0]["op"] == "add"


def test_history_does_not_create_database_until_requested(
    client, database_path
):
    """Building the app has no filesystem side effect; the request does."""
    assert not database_path.exists()

    get_history(client)

    assert database_path.exists()
