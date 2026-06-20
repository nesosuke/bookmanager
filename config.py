"""Centralised configuration.

Reads settings from environment variables (optionally from a local .env file)
with sensible defaults so the app still runs out of the box.
"""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional
    pass

# MongoDB connection string. The database name is part of the URI.
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/bookmeter")

# Flask session secret. MUST be overridden in production.
SECRET_KEY = os.environ.get("SECRET_KEY", "super secret string")
