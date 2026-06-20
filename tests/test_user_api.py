"""Reading-status recording and aggregation."""
import json


def _login(client, username):
    """Inject a logged-in session for the test client."""
    with client.session_transaction() as sess:
        sess["username"] = username


def _record(client, isbn, status):
    return client.post(
        "/api/v1/record",
        data=json.dumps({"isbn": isbn, "status": status}),
        content_type="application/json",
    )


def test_record_requires_login(client):
    assert _record(client, "111", "read").status_code == 401


def test_record_and_aggregate(client):
    _login(client, "neso")
    assert _record(client, "111", "read").status_code == 200
    assert _record(client, "222", "reading").status_code == 200
    assert _record(client, "333", "wish").status_code == 200

    res = client.get("/api/v1/user/neso")
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data == {
        "username": "neso",
        "read": 1,
        "reading": 1,
        "unread": 0,
        "wish": 1,
    }


def test_record_is_idempotent_per_isbn(client):
    """Re-recording the same (user, isbn) updates rather than duplicates."""
    _login(client, "neso")
    _record(client, "111", "reading")
    _record(client, "111", "read")

    data = json.loads(client.get("/api/v1/user/neso").data)
    assert data["read"] == 1
    assert data["reading"] == 0


def test_reading_status_creates_unread(client, mongo_db):
    # No record yet for this isbn.
    client.get("/api/v1/user/neso/999")
    doc = mongo_db.status.find_one({"username": "neso", "isbn": "999"})
    assert doc is not None
    assert doc["status"] == "unread"
