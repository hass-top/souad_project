"""Basic tests for NADA Association Website."""
import pytest
from app import create_app


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app(config_class=lambda: type('Config', (), {
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///test.db',
        'WTF_CSRF_ENABLED': False,
    })())
    
    with app.app_context():
        from extensions import db
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


def test_app_exists(app):
    """Test that the app instance is created."""
    assert app is not None


def test_app_is_flask_app(app):
    """Test that the app is a Flask application."""
    from flask import Flask
    assert isinstance(app, Flask)