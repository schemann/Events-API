"""Integration tests: HTTP requests against a running Events API (see conftest.BASE_URL)."""
from tests.conftest import unique_username


# Happy paths

def test_health_endpoint_returns_healthy(api, base_url):
    """GET /api/health answers 200 with status healthy and the running version."""
    response = api.get(f"{base_url}/api/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert isinstance(body["version"], str) and body["version"]


def test_register_user_creates_new_user(api, base_url):
    """Registering a new username returns 201 and the created user."""
    username = unique_username("register")

    response = api.post(f"{base_url}/api/auth/register",
                        json={"username": username, "password": "pw-123456"})

    assert response.status_code == 201
    body = response.json()
    assert body["user"]["username"] == username
    assert "password_hash" not in body["user"]


def test_login_returns_jwt_token(api, base_url, credentials):
    """Logging in with a known user returns 200 and an access token."""
    response = api.post(f"{base_url}/api/auth/login", json=credentials)

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"].count(".") == 2
    assert body["user"]["username"] == credentials["username"]


def test_create_public_event_requires_auth_and_succeeds_with_token(api, base_url,
                                                                   auth_headers, event_payload):
    """POST /api/events with a valid token returns 201 and echoes the event fields."""
    payload = event_payload()

    response = api.post(f"{base_url}/api/events", json=payload, headers=auth_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == payload["title"]
    assert body["date"] == payload["date"]
    assert body["location"] == payload["location"]
    assert body["capacity"] == payload["capacity"]
    assert body["is_public"] is True


def test_rsvp_to_public_event_succeeds(api, base_url, auth_headers, event_payload):
    """An authenticated user can RSVP to a public event; the RSVP shows in the event's list."""
    event = api.post(f"{base_url}/api/events", json=event_payload(),
                     headers=auth_headers).json()

    response = api.post(f"{base_url}/api/rsvps/event/{event['id']}",
                        json={"attending": True}, headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["event_id"] == event["id"]
    assert response.json()["attending"] is True
    listing = api.get(f"{base_url}/api/rsvps/event/{event['id']}").json()
    assert listing["stats"]["attending"] == 1


# Error and edge cases

def test_duplicate_registration_is_rejected(api, base_url, credentials):
    """Registering the same username twice returns 400 the second time."""
    response = api.post(f"{base_url}/api/auth/register", json=credentials)

    assert response.status_code == 400
    assert "already exists" in response.json()["error"]


def test_login_with_wrong_password_is_rejected(api, base_url, credentials):
    """A wrong password returns 401 and no token."""
    response = api.post(f"{base_url}/api/auth/login",
                        json={"username": credentials["username"], "password": "wrong"})

    assert response.status_code == 401
    assert "access_token" not in response.json()


def test_create_event_without_auth_is_unauthorized(api, base_url, event_payload):
    """POST /api/events without a token returns 401."""
    response = api.post(f"{base_url}/api/events", json=event_payload())

    assert response.status_code == 401


def test_rsvp_to_private_event_without_auth_is_unauthorized(api, base_url,
                                                            auth_headers, event_payload):
    """RSVP to a non-public event without a token returns 401 with a helpful message."""
    event = api.post(f"{base_url}/api/events", json=event_payload(is_public=False),
                     headers=auth_headers).json()

    response = api.post(f"{base_url}/api/rsvps/event/{event['id']}", json={"attending": True})

    assert response.status_code == 401
    assert response.json()["error"] == "Authentication required for this event"


def test_create_event_with_invalid_date_is_rejected(api, base_url, auth_headers, event_payload):
    """A date that is not ISO 8601 returns 400."""
    response = api.post(f"{base_url}/api/events", json=event_payload(date="next friday"),
                        headers=auth_headers)

    assert response.status_code == 400
    assert "Invalid date format" in response.json()["error"]
