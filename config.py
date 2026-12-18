"""Application configuration. Relative paths are resolved from this file."""
import os
from pathlib import Path
import secrets

# Finds the main project directory.
BASE_DIR = Path(__file__).resolve().parent

class Config:
    # Generates or retrieves a secret key for session protection.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

    # Defines the location of the SQLite database.
    DATABASE = str(BASE_DIR / "database" / "travel.db")

    # Prevents JavaScript from directly accessing the session cookie.
    SESSION_COOKIE_HTTPONLY = True

    # Restricts session cookies in cross-site requests.
    SESSION_COOKIE_SAMESITE = "Lax"

    # Enables HTTPS-only session cookies when configured.
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE") == "1"

    # Limits the request body size to 64 KiB.
    MAX_CONTENT_LENGTH = 64 * 1024
