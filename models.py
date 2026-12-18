"""Database models of the Evently API: users, events and RSVPs."""
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """A registered user, optionally an administrator."""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    rsvps = db.relationship('RSVP', backref='user', lazy=True)
    events = db.relationship('Event', backref='creator', lazy=True)

    def set_password(self, password):
        """Store a salted hash of the given password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Return True if the password matches the stored hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Return the user as a JSON-serialisable dict (without the password hash)."""
        return {
            'id': self.id,
            'username': self.username,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Event(db.Model):  # pylint: disable=too-few-public-methods
    """An event that users can RSVP to."""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200), nullable=True)
    capacity = db.Column(db.Integer, nullable=True)  # None means unlimited
    is_public = db.Column(db.Boolean, default=True, nullable=False)
    requires_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    rsvps = db.relationship('RSVP', backref='event', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        """Return the event with its RSVP count and attendee ids as a dict."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'date': self.date.isoformat() if self.date else None,
            'location': self.location,
            'capacity': self.capacity,
            'is_public': self.is_public,
            'requires_admin': self.requires_admin,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'rsvp_count': len(self.rsvps),
            'attendees': [rsvp.user_id for rsvp in self.rsvps
                          if rsvp.attending and rsvp.user_id is not None]
        }


class RSVP(db.Model):  # pylint: disable=too-few-public-methods
    """A user's answer (attending or not) to an event."""
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    # True = going, False = not going
    attending = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    def to_dict(self):
        """Return the RSVP as a JSON-serialisable dict."""
        return {
            'id': self.id,
            'event_id': self.event_id,
            'user_id': self.user_id,
            'attending': self.attending,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
