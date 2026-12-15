"""Admin tests for NADA Association Website."""
import pytest


def test_admin_dashboard(client):
    """Test the admin dashboard loads (redirects to login when not authenticated)."""
    response = client.get("/ar/admin/")
    assert response.status_code in (200, 302)


def test_admin_users(client):
    """Test the admin users page loads."""
    response = client.get("/ar/admin/users")
    assert response.status_code in (200, 302)