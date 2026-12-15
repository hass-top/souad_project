"""Authentication tests for NADA Association Website."""
import pytest


def test_login_page(client):
    """Test the login page loads."""
    response = client.get("/login")
    assert response.status_code == 200


def test_register_page(client):
    """Test the registration page loads."""
    response = client.get("/register")
    assert response.status_code == 200


def test_logout(client):
    """Test the logout endpoint."""
    response = client.get("/logout")
    assert response.status_code in (200, 302)