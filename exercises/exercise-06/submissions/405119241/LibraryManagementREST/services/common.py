"""Small shared utilities for JSON requests, validation and SQLite."""
import sqlite3
from contextlib import contextmanager

import requests
from flask import request
from werkzeug.exceptions import HTTPException

from config import DATA_DIR


class APIError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def configure(app):
    @app.errorhandler(APIError)
    def handle_error(error):
        return {"error": str(error)}, error.status

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return {"error": error.description}, error.code

    @app.get("/health")
    def health():
        return {"status": "ok"}


@contextmanager
def database(filename, write=False):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATA_DIR / filename, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        # Serialize decision + update when stock or membership is at stake.
        if write:
            connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise APIError("A JSON object is required.")
    return data


def required_text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise APIError(f"{field} must be a non-empty string.")
    return value.strip()


def positive_integer(data, field):
    value = data.get(field)
    if type(value) is not int or not 1 <= value <= 2**63 - 1:
        raise APIError(f"{field} must be a positive integer.")
    return value


def api_request(method, url, data=None):
    """Call another REST service and preserve its useful error message."""
    try:
        response = requests.request(method, url, json=data, timeout=5)
    except requests.RequestException as error:
        raise APIError("A required service is unavailable. Try again.", 503) from error

    try:
        result = response.json()
    except ValueError as error:
        raise APIError("A service returned an invalid response.", 502) from error

    if not response.ok:
        message = result.get("error", "Service request failed.") if isinstance(result, dict) else "Service request failed."
        raise APIError(message, response.status_code)
    return result
