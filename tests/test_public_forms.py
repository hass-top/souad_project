"""Tests for public forms (beneficiaire, join, contact, track) and their DB writes."""
import uuid

import pytest
from sqlalchemy import text


def _get_csrf_token(client, path: str) -> str:
    """Fetch a page and extract the CSRF token from the rendered HTML."""
    resp = client.get(path)
    assert resp.status_code == 200, f"GET {path} -> {resp.status_code}"
    html = resp.get_data(as_text=True)
    marker = 'name="csrf_token" value="'
    idx = html.find(marker)
    assert idx != -1, f"csrf_token not found in {path}"
    start = idx + len(marker)
    end = html.find('"', start)
    assert end != -1
    return html[start:end]


def _seed_group(app) -> int:
    with app.app_context():
        from app.extensions import db
        row = db.session.execute(text(
            "INSERT INTO target_groups (name_ar, name_fr, position) "
            "VALUES ('أطفال', 'Enfants', 1) RETURNING id"
        )).scalar()
        db.session.commit()
        return int(row)


def _seed_service(app) -> None:
    with app.app_context():
        from app.extensions import db
        db.session.execute(text(
            "INSERT INTO services (title_ar, title_fr, position) VALUES ('دعم', 'Support', 1)"
        ))
        db.session.commit()


def _seed_project(app) -> int:
    slug = f"proj-{uuid.uuid4().hex[:8]}"
    with app.app_context():
        from app.extensions import db
        row = db.session.execute(text(
            "INSERT INTO projects (slug, title_ar, title_fr, description_ar, description_fr, "
            "is_active, position) "
            "VALUES (:slug, 'مشروع', 'Projet', 'desc ar', 'desc fr', TRUE, 1) RETURNING id"
        ), {"slug": slug}).scalar()
        db.session.commit()
        return int(row)


# ------------------------------------------------------------------ pages
@pytest.mark.parametrize("path", [
    "/fr/beneficiaire",
    "/ar/beneficiaire",
    "/fr/join",
    "/ar/join",
    "/fr/contact",
    "/ar/contact",
    "/fr/suivi",
])
def test_public_form_pages_load(client, path):
    resp = client.get(path)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'name="csrf_token"' in html or path.endswith("/suivi")


@pytest.mark.parametrize("path, sections", [
    ("/fr/beneficiaire", 3),
    ("/ar/beneficiaire", 3),
    ("/fr/join", 4),
    ("/ar/join", 4),
])
def test_public_form_sections_are_organized(client, path, sections):
    """Les formulaires publics sont découpés en sections cohérentes."""
    html = client.get(path).get_data(as_text=True)
    assert html.count('class="form-section"') == sections
    assert html.count('class="form-section-title"') == sections


# ------------------------------------------------------------ beneficiaire
def test_beneficiaire_post_success(client, app):
    group_id = _seed_group(app)
    _seed_service(app)
    token = _get_csrf_token(client, "/fr/beneficiaire")

    from unittest.mock import patch
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post("/fr/beneficiaire", data={
            "csrf_token": token,
            "full_name": "Ali Test",
            "phone": "0600000000",
            "email": "ali@example.com",
            "city": "Casablanca",
            "address": "Rue 1",
            "target_group_id": str(group_id),
            "need_type": "Support",
            "need_other": "",
            "description": "Besoin d'aide pour la scolarité des enfants.",
            "family_size": "4",
            "children_ages": "8, 10",
            "consent": "on",
        }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    location = resp.headers.get("Location", "")
    assert "/fr/suivi" in location
    mock_notify.assert_called_once()

    with app.app_context():
        from app.extensions import db
        ref = db.session.execute(text(
            "SELECT reference, status FROM beneficiary_requests ORDER BY id DESC LIMIT 1"
        )).fetchone()
        assert ref is not None
        assert ref[0].startswith("BEN-")
        assert ref[1] == "new"


def test_beneficiaire_post_missing_required(client, app):
    group_id = _seed_group(app)
    token = _get_csrf_token(client, "/fr/beneficiaire")

    from unittest.mock import patch
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post("/fr/beneficiaire", data={
            "csrf_token": token,
            "full_name": "Al",              # trop court
            "phone": "0600000000",
            "target_group_id": str(group_id),
            "need_type": "Support",
            "description": "short",         # trop court
            "consent": "on",
        })

    assert resp.status_code == 400
    mock_notify.assert_not_called()


def test_beneficiaire_post_without_consent_rejected(client, app):
    group_id = _seed_group(app)
    token = _get_csrf_token(client, "/fr/beneficiaire")

    from unittest.mock import patch
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post("/fr/beneficiaire", data={
            "csrf_token": token,
            "full_name": "Ali Test",
            "phone": "0600000000",
            "target_group_id": str(group_id),
            "need_type": "Support",
            "description": "Une description suffisamment longue.",
        })

    assert resp.status_code == 400
    mock_notify.assert_not_called()


# --------------------------------------------------------------------- join
def test_join_post_success(client, app):
    project_id = _seed_project(app)
    token = _get_csrf_token(client, "/fr/join")

    from unittest.mock import patch
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post("/fr/join", data={
            "csrf_token": token,
            "request_type": "volunteer",
            "full_name": "Sara Test",
            "phone": "0612345678",
            "email": "sara@example.com",
            "city": "Rabat",
            "profession": "Teacher",
            "availability": "Weekends",
            "project_id": str(project_id),
            "skills": "Teaching",
            "motivation": "I want to help.",
        }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    assert "/fr/suivi" in resp.headers.get("Location", "")
    mock_notify.assert_called_once()

    with app.app_context():
        from app.extensions import db
        row = db.session.execute(text(
            "SELECT reference, request_type, status FROM volunteers ORDER BY id DESC LIMIT 1"
        )).fetchone()
        assert row is not None
        assert row[0].startswith("VOL-")
        assert row[1] == "volunteer"
        assert row[2] == "pending"


def test_join_post_bad_email_rejected(client, app):
    token = _get_csrf_token(client, "/fr/join")

    from unittest.mock import patch
    with patch("app.blueprints.public.public_forms.notify_email") as mock_notify:
        resp = client.post("/fr/join", data={
            "csrf_token": token,
            "request_type": "member",
            "full_name": "Sara Test",
            "phone": "0612345678",
            "email": "not-an-email",
        })

    assert resp.status_code == 400
    mock_notify.assert_not_called()


# ------------------------------------------------------------------ contact
def test_contact_post_success(client, app):
    token = _get_csrf_token(client, "/fr/contact")

    from unittest.mock import patch
    with patch("app.blueprints.public.pages.notify_email") as mock_notify:
        resp = client.post("/fr/contact", data={
            "csrf_token": token,
            "full_name": "John Doe",
            "email": "john@example.com",
            "phone": "0600000000",
            "subject": "Hello",
            "message": "This is a test message.",
        }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    assert "/fr/contact" in resp.headers.get("Location", "")
    mock_notify.assert_called_once()

    with app.app_context():
        from app.extensions import db
        row = db.session.execute(text(
            "SELECT full_name, email, message FROM contact_messages ORDER BY id DESC LIMIT 1"
        )).fetchone()
        assert row is not None
        assert row[0] == "John Doe"
        assert row[1] == "john@example.com"


def test_contact_post_short_message_rejected(client, app):
    token = _get_csrf_token(client, "/fr/contact")

    from unittest.mock import patch
    with patch("app.blueprints.public.pages.notify_email") as mock_notify:
        resp = client.post("/fr/contact", data={
            "csrf_token": token,
            "full_name": "John Doe",
            "email": "john@example.com",
            "message": "hey",  # < 5
        })

    assert resp.status_code == 400
    mock_notify.assert_not_called()


# -------------------------------------------------------------------- track
def test_track_page_unknown_ref(client):
    resp = client.get("/fr/suivi?ref=DOESNOTEXIST")
    assert resp.status_code == 200


def test_track_page_finds_created_request(client, app):
    group_id = _seed_group(app)
    token = _get_csrf_token(client, "/fr/beneficiaire")

    from unittest.mock import patch
    with patch("app.blueprints.public.public_forms.notify_email"):
        client.post("/fr/beneficiaire", data={
            "csrf_token": token,
            "full_name": "Track Me",
            "phone": "0600000000",
            "target_group_id": str(group_id),
            "need_type": "Support",
            "description": "Une description suffisamment longue.",
            "consent": "on",
        })

    with app.app_context():
        from app.extensions import db
        ref = db.session.execute(text(
            "SELECT reference FROM beneficiary_requests ORDER BY id DESC LIMIT 1"
        )).scalar()

    resp = client.get(f"/fr/suivi?ref={ref}")
    assert resp.status_code == 200
    assert ref in resp.get_data(as_text=True)


# --------------------------------------------------------------------- CSRF
def test_post_without_csrf_token_is_rejected(client):
    resp = client.post("/fr/contact", data={
        "full_name": "John Doe",
        "email": "john@example.com",
        "message": "This is a test message.",
    }, follow_redirects=False)
    # Redirection avec flash (pas de 500), ou 400 selon configuration
    assert resp.status_code in (302, 303, 400)


def test_csrf_failure_does_not_redirect_to_external_site(client):
    resp = client.post("/fr/contact", data={
        "full_name": "John Doe",
        "email": "john@example.com",
        "message": "This is a test message.",
    }, headers={"Referer": "https://evil.example.com/phish"}, follow_redirects=False)
    assert resp.status_code in (302, 303)
    assert "evil.example.com" not in resp.headers.get("Location", "")
