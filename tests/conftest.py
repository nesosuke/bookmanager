"""Shared pytest fixtures.

The app modules (`user`, `book`) hold a module-level `mongo` object created by
Flask-PyMongo. We swap each one's `.db` for a fresh mongomock database so the
API can be exercised without a running MongoDB.
"""
import mongomock
import pytest

import app as app_module
import auth
import book
import user


class _FakeMongo:
    """Stand-in for the Flask-PyMongo object exposing just `.db`."""

    def __init__(self, db):
        self.db = db


@pytest.fixture
def mongo_db(monkeypatch):
    db = mongomock.MongoClient()["bookmeter"]
    fake = _FakeMongo(db)
    monkeypatch.setattr(user, "mongo", fake)
    monkeypatch.setattr(book, "mongo", fake)
    monkeypatch.setattr(auth, "mongo", fake)
    return db


@pytest.fixture
def client(mongo_db):
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()
