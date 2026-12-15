"""Basic tests for NADA Association Website."""
import pytest


def test_app_exists(app):
    """Test that the app instance is created."""
    assert app is not None


def test_app_is_flask_app(app):
    """Test that the app is a Flask application."""
    from flask import Flask
    assert isinstance(app, Flask)


def test_home_page(client):
    """Test the home page loads."""
    response = client.get("/")
    assert response.status_code == 200


def test_about_page(client):
    """Test the about page loads."""
    response = client.get("/ar/about")
    assert response.status_code == 200