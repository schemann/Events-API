"""Shared fixtures for the Events API tests.

Integration tests talk over HTTP to a running Events API. The base URL defaults to
http://localhost:5000 and can be overridden with the EVENTS_API_BASE_URL environment variable.
"""
import os
import time
import uuid

import pytest
import requests

BASE_URL = os.environ.get("EVENTS_API_BASE_URL", "http://localhost:5000").rstrip("/")
TIMEOUT = 10


def unique_username(prefix="user"):
    """Return a username that has not been used before (timestamp plus random suffix)."""
    return f"{prefix}_{int(time.time() * 1000)}_{uuid.uuid4().hex[:6]}"


@pytest.fixture(name="base_url")
def fixture_base_url():
    """Base URL of the running Events API."""
    return BASE_URL


@pytest.fixture(name="api")
def fixture_api():
    """A requests session with a default timeout, closed after the test."""
    session = requests.Session()
    original = session.request

    def request_with_timeout(method, url, **kwargs):
        kwargs.setdefault("timeout", TIMEOUT)
        return original(method, url, **kwargs)

    session.request = request_with_timeout
    yield session
    session.close()


@pytest.fixture(name="credentials")
def fixture_credentials(api, base_url):
    """Register a fresh user and return its username and password."""
    username = unique_username()
    password = "S3cure-pass!"
    response = api.post(f"{base_url}/api/auth/register",
                        json={"username": username, "password": password})
    assert response.status_code == 201, response.text
    return {"username": username, "password": password}


@pytest.fixture(name="auth_headers")
def fixture_auth_headers(api, base_url, credentials):
    """Register a user, log in and return an Authorization header with a valid JWT."""
    response = api.post(f"{base_url}/api/auth/login", json=credentials)
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture(name="event_payload")
def fixture_event_payload():
    """Return a factory for valid event bodies."""
    def make(**overrides):
        payload = {
            "title": f"Meetup {uuid.uuid4().hex[:8]}",
            "description": "Integration test event",
            "date": "2030-06-15T18:00:00",
            "location": "Wuppertal",
            "capacity": 50,
            "is_public": True,
        }
        payload.update(overrides)
        return payload
    return make
