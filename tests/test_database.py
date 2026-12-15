"""Database tests for NADA Association Website."""
import pytest


def test_database_connection(app):
    """Test database connection works."""
    with app.app_context():
        from app.extensions import db
        # Simple query to verify connection works
        from sqlalchemy import text
        result = db.session.execute(text("SELECT 1")).scalar()
        assert result == 1


def test_user_model(app):
    """Test User model creation."""
    with app.app_context():
        from app.extensions import db
        from app.models.user import User
        from werkzeug.security import generate_password_hash

        user = User(
            full_name="Test User",
            email="test@example.com",
            password_hash=generate_password_hash("password123"),
            role="user",
        )
        db.session.add(user)
        db.session.commit()

        assert user.id is not None

        # Cleanup
        db.session.delete(user)
        db.session.commit()
