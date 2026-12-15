"""NADA Flask - Database connection management."""
import os
from . import db


def get_db():
    """Get the database instance."""
    return db


def close_db(error):
    """Close database connection at end of request."""
    pass  # SQLAlchemy handles this via teardown_appcontext


def init_db(app):
    """Initialize database with the app."""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()