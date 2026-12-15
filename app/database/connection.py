"""NADA Flask - Database connection management."""

from . import db
from .db_raw import execute, query  # noqa: F401  (re-exporté pour les routes)


def get_db():
    """Get the database instance."""
    return db


def close_db(error=None):
    """Close database connection at end of request."""
    db.session.remove()


def init_db(app):
    """Initialize database with the app."""
    db.init_app(app)

    with app.app_context():
        db.create_all()