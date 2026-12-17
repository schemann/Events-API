"""Unit tests for the data models: pure Python, no HTTP and no database."""
from datetime import datetime

from models import Event, RSVP, User


def test_user_password_hashing_behaves_correctly():
    """set_password stores a salted hash, and check_password accepts only the right password."""
    user = User(username="alice")
    user.set_password("correct horse")

    assert user.password_hash != "correct horse"
    assert user.check_password("correct horse")
    assert not user.check_password("wrong horse")


def test_same_password_gets_a_different_hash_per_user():
    """Two users with the same password get different hashes because each hash is salted."""
    first, second = User(username="a"), User(username="b")
    first.set_password("same-password")
    second.set_password("same-password")

    assert first.password_hash != second.password_hash


def test_event_to_dict_lists_only_attending_users():
    """to_dict counts every RSVP but lists only users who are attending."""
    event = Event(title="Launch", date=datetime(2030, 1, 2, 18, 0), is_public=True)
    event.rsvps = [
        RSVP(user_id=1, attending=True),
        RSVP(user_id=2, attending=False),
        RSVP(user_id=None, attending=True),
    ]

    data = event.to_dict()

    assert data["title"] == "Launch"
    assert data["date"] == "2030-01-02T18:00:00"
    assert data["rsvp_count"] == 3
    assert data["attendees"] == [1]
