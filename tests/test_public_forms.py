"""Tests for public forms (beneficiaire, join, contact, track) and email notifications."""
import pytest
from unittest.mock import patch


def _get_csrf_token(client, path: str) -> str:
    """Fetch a page and extract csrf_token from HTML (simple parse)."""
    resp = client.get(path)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    # very small helper: find name="csrf_token" value="..."
    marker = 'name="csrf_token" value="'
    idx = html.find(marker)
    assert idx != -1, "csrf_token not found in page"
    start = idx + len(marker)
    end = html.find('"', start)
    assert end != -1
    return html[start:end]


def test_beneficiaire_get_ok(client):
    resp = client.get("/fr/beneficiaire")
    assert resp.status_code == 200


def test_join_get_ok(client):
    resp = client.get("/fr/join")
    assert resp.status_code == 200


def test_contact_get_ok(client):
    resp = client.get("/fr/contact")
    assert resp.status_code == 200


def test_beneficiaire_post_success(client, app):
    # Seed minimal data needed
    with app.app_context():
        from app.extensions import db
        from sqlalchemy import text
        # Insert a target group and a service
        db.session.execute(text(
            "INSERT INTO target_groups (name_ar, name_fr, position) VALUES ('أطفال', 'Enfants', 1)"
        ))
        db.session.execute(text(
            "INSERT INTO services (title_ar, title_fr, position) VALUES ('دعم', 'Support', 1)"
        ))
        db.session.commit()

    token = _get_csrf_token(client, "/fr/beneficiaire")
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post(
            "/fr/beneficiaire",
            data={
                "csrf_token": token,
                "full_name": "Ali Test",
                "phone": "0600000000",
                "email": "ali@example.com",
                "city": "Casablanca",
                "address": "Rue 1",
                "target_group_id": "1",
                "need_type": "Support",
                "need_other": "",
                "description": "Besoin d'aide pour scolarité des enfants.",
                "family_size": "4",
                "children_ages": "8, 10",
                "consent": "on",
            },
            follow_redirects=False,
        )
    # Should redirect to track with ref
    assert resp.status_code in (302, 303)
    assert "/fr/suivi" in resp.headers.get("Location", "")
    mock_notify.assert_called_once()


def test_beneficiaire_post_missing_required(client, app):
    with app.app_context():
        from app.extensions import db
        from sqlalchemy import text
        db.session.execute(text(
            "INSERT INTO target_groups (name_ar, name_fr, position) VALUES ('أطفال', 'Enfants', 1)"
        ))
        db.session.commit()
    token = _get_csrf_token(client, "/fr/beneficiaire")
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post(
            "/fr/beneficiaire",
            data={
                "csrf_token": token,
                "full_name": "Al",  # too short
                "phone": "0600000000",
                "target_group_id": "1",
                "need_type": "Support",
                "description": "short",  # too short
                "consent": "on",
            },
        )
    assert resp.status_code == 400
    mock_notify.assert_not_called()


def test_join_post_success(client, app):
    with app.app_context():
        from app.extensions import db
        from sqlalchemy import text
        db.session.execute(text(
            "INSERT INTO projects (slug, title_ar, title_fr, description_ar, description_fr, is_active, position) "
            "VALUES ('proj1', 'مشروع', 'Projet 1', 'desc ar', 'desc fr', 1, 1)"
        ))
        db.session.commit()
    token = _get_csrf_token(client, "/fr/join")
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post(
            "/fr/join",
            data={
                "csrf_token": token,
                "request_type": "volunteer",
                "full_name": "Sara Test",
                "phone": "0612345678",
                "email": "sara@example.com",
                "city": "Rabat",
                "profession": "Teacher",
                "availability": "Weekends",
                "project_id": "1",
                "skills": "Teaching",
                "motivation": "I want to help.",
            },
            follow_redirects=False,
        )
    assert resp.status_code in (302, 303)
    assert "/fr/suivi" in resp.headers.get("Location", "")
    mock_notify.assert_called_once()


def test_contact_post_success(client, app):
    token = _get_csrf_token(client, "/fr/contact")
    with patch("app.blueprints.public.pages.notify_email") as mock_notify:
        resp = client.post(
            "/fr/contact",
            data={
                "csrf_token": token,
                "full_name": "John Doe",
                "email": "john@example.com",
                "phone": "0600000000",
                "subject": "Hello",
                "message": "This is a test message.",
            },
            follow_redirects=False,
        )
    assert resp.status_code in (302, 303)
    assert "/fr/contact" in resp.headers.get("Location", "")
    mock_notify.assert_called_once()


def test_track_page(client):
    resp = client.get("/fr/suivi?ref=DOESNOTEXIST")
    assert resp.status_code == 200
