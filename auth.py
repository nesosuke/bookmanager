#!/usr/bin/python3
"""User accounts and credential verification.

Accounts live in DB:bookmeter/users with salted password hashes
(werkzeug). Login state itself is kept in the Flask session (see app.py).
"""
from flask import Flask
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config["MONGO_URI"] = config.MONGO_URI
mongo = PyMongo(app)


# create an account in DB:bookmeter/users
def register_user(username, password):
    if not username or not password:
        return {"ok": False, "error": "username and password are required"}
    if mongo.db.users.find_one({"username": username}) is not None:
        return {"ok": False, "error": "username already taken"}
    mongo.db.users.insert_one({
        "username": username,
        "password_hash": generate_password_hash(password),
    })
    return {"ok": True, "username": username}


# verify a username/password pair against DB:bookmeter/users
def verify_user(username, password):
    doc = mongo.db.users.find_one({"username": username})
    if doc is None:
        return False
    return check_password_hash(doc["password_hash"], password)
