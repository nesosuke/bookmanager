"""Registration, login/logout and session-backed identity."""
import json


def _post(client, path, **body):
    return client.post(path, data=json.dumps(body), content_type="application/json")


def test_register_then_login(client):
    res = _post(client, "/api/v1/auth/register", username="alice", password="pw1")
    assert res.status_code == 200
    assert json.loads(res.data)["ok"] is True

    res = _post(client, "/api/v1/auth/login", username="alice", password="pw1")
    assert res.status_code == 200
    assert json.loads(res.data)["username"] == "alice"

    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert json.loads(me.data)["username"] == "alice"


def test_register_duplicate_rejected(client):
    _post(client, "/api/v1/auth/register", username="bob", password="pw")
    res = _post(client, "/api/v1/auth/register", username="bob", password="pw")
    assert res.status_code == 400
    assert json.loads(res.data)["ok"] is False


def test_login_wrong_password(client):
    _post(client, "/api/v1/auth/register", username="carol", password="right")
    res = _post(client, "/api/v1/auth/login", username="carol", password="wrong")
    assert res.status_code == 401


def test_me_requires_login(client):
    assert client.get("/api/v1/auth/me").status_code == 401


def test_logout_clears_session(client):
    _post(client, "/api/v1/auth/register", username="dave", password="pw")
    _post(client, "/api/v1/auth/login", username="dave", password="pw")
    assert client.post("/api/v1/auth/logout").status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401
