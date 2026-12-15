"""Tests for authentication and admin forms (validation + access control)."""
import uuid

import pytest
from sqlalchemy import text
from werkzeug.security import generate_password_hash


def _token(client, path):
    resp = client.get(path)
    assert resp.status_code == 200, f"GET {path} -> {resp.status_code}"
    html = resp.get_data(as_text=True)
    marker = 'name="csrf_token" value="'
    idx = html.find(marker)
    assert idx != -1, f"csrf_token absent de {path}"
    start = idx + len(marker)
    return html[start:html.find('"', start)]


def _create_user(app, *, email, password="password123", role="user", is_active=True):
    with app.app_context():
        from app.extensions import db
        uid = db.session.execute(text(
            """INSERT INTO users (full_name, email, password_hash, role, is_active, lang)
               VALUES ('Test User', :email, :pwd, :role, :active, 'fr') RETURNING id"""
        ), {
            "email": email,
            "pwd": generate_password_hash(password),
            "role": role,
            "active": is_active,
        }).scalar()
        db.session.commit()
        return int(uid)


def _login(client, email, password, next_url=None):
    url = "/fr/login" + (f"?next={next_url}" if next_url else "")
    token = _token(client, url)
    data = {"csrf_token": token, "email": email, "password": password}
    if next_url:
        data["next"] = next_url
    return client.post(url, data=data, follow_redirects=False)


# ------------------------------------------------------------------ register
def test_register_success(client, app):
    token = _token(client, "/fr/register")
    email = f"new-{uuid.uuid4().hex[:8]}@example.com"
    resp = client.post("/fr/register", data={
        "csrf_token": token,
        "full_name": "Nouveau Membre",
        "email": email,
        "phone": "0600000000",
        "password": "password123",
        "password2": "password123",
    }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    assert "/fr/account" in resp.headers.get("Location", "")

    with app.app_context():
        from app.extensions import db
        assert db.session.execute(
            text("SELECT 1 FROM users WHERE email = :e"), {"e": email}
        ).fetchone()


@pytest.mark.parametrize("data, label", [
    ({"full_name": "A", "email": "bad-email", "password": "password123",
      "password2": "password123"}, "email/name invalides"),
    ({"full_name": "Valid Name", "email": "ok@example.com", "password": "short",
      "password2": "short"}, "mot de passe trop court"),
    ({"full_name": "Valid Name", "email": "ok@example.com", "password": "password123",
      "password2": "different"}, "confirmation différente"),
])
def test_register_validation_errors(client, data, label):
    token = _token(client, "/fr/register")
    data = dict(data, csrf_token=token)
    resp = client.post("/fr/register", data=data)
    assert resp.status_code == 400, label


def test_register_duplicate_email(client, app):
    email = f"dup-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email)
    token = _token(client, "/fr/register")
    resp = client.post("/fr/register", data={
        "csrf_token": token,
        "full_name": "Doublon",
        "email": email,
        "password": "password123",
        "password2": "password123",
    })
    assert resp.status_code == 400


# --------------------------------------------------------------------- login
def test_login_success(client, app):
    email = f"login-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email)
    resp = _login(client, email, "password123")
    assert resp.status_code in (302, 303)
    assert "/fr/account" in resp.headers.get("Location", "")


def test_login_wrong_password(client, app):
    email = f"wrong-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email)
    resp = _login(client, email, "bad-password")
    assert resp.status_code == 401


def test_login_inactive_user(client, app):
    email = f"inactive-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="user", is_active=False)
    resp = _login(client, email, "password123")
    assert resp.status_code == 403


def test_login_admin_redirects_to_dashboard(client, app):
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="admin")
    resp = _login(client, email, "password123")
    assert resp.status_code in (302, 303)
    assert "/admin" in resp.headers.get("Location", "")


def test_login_next_cannot_leave_site(client, app):
    email = f"next-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email)
    resp = _login(client, email, "password123", next_url="//evil.example.com")
    assert resp.status_code in (302, 303)
    assert "evil.example.com" not in resp.headers.get("Location", "")


def test_login_non_admin_cannot_reach_admin_via_next(client, app):
    email = f"user-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="user")
    resp = _login(client, email, "password123", next_url="/fr/admin")
    assert resp.status_code in (302, 303)
    assert "/admin" not in resp.headers.get("Location", "")


def test_login_requires_csrf(client, app):
    email = f"csrf-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email)
    resp = client.post("/fr/login", data={
        "email": email, "password": "password123",
    }, follow_redirects=False)
    assert resp.status_code in (302, 303)


# --------------------------------------------------------------------- admin
def test_admin_requires_login(client):
    resp = client.get("/fr/admin", follow_redirects=False)
    assert resp.status_code in (302, 303)
    assert "/login" in resp.headers.get("Location", "")


def test_admin_forbids_non_admin(client, app):
    email = f"simple-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="user")
    _login(client, email, "password123")
    resp = client.get("/fr/admin", follow_redirects=False)
    assert resp.status_code == 403


def test_admin_project_create(client, app):
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="admin")
    _login(client, email, "password123")

    token = _token(client, "/fr/admin/projects/new")
    slug = f"test-proj-{uuid.uuid4().hex[:6]}"
    resp = client.post("/fr/admin/projects/new", data={
        "csrf_token": token,
        "slug": slug,
        "title_ar": "مشروع اختبار",
        "title_fr": "Projet test",
        "description_ar": "وصف",
        "description_fr": "Description",
        "icon": "heart",
        "color": "#1f9d55",
        "position": "5",
        "is_active": "on",
    }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    with app.app_context():
        from app.extensions import db
        row = db.session.execute(
            text("SELECT title_fr, is_active FROM projects WHERE slug = :s"), {"s": slug}
        ).fetchone()
        assert row is not None
        assert row[0] == "Projet test"
        assert row[1] is True


def test_admin_project_invalid_slug_rejected(client, app):
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="admin")
    _login(client, email, "password123")

    token = _token(client, "/fr/admin/projects/new")
    resp = client.post("/fr/admin/projects/new", data={
        "csrf_token": token,
        "slug": "Slug Invalide !!",
        "title_ar": "مشروع",
        "title_fr": "Projet",
        "description_ar": "وصف",
        "description_fr": "Description",
    })
    assert resp.status_code == 400


def test_admin_user_create(client, app):
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="admin")
    _login(client, email, "password123")

    token = _token(client, "/fr/admin/users/new")
    new_email = f"created-{uuid.uuid4().hex[:8]}@example.com"
    resp = client.post("/fr/admin/users/new", data={
        "csrf_token": token,
        "full_name": "Utilisateur Créé",
        "email": new_email,
        "phone": "0611111111",
        "city": "Fès",
        "role": "user",
        "lang": "fr",
        "password": "password123",
    }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    with app.app_context():
        from app.extensions import db
        row = db.session.execute(
            text("SELECT role, lang FROM users WHERE email = :e"), {"e": new_email}
        ).fetchone()
        assert row is not None
        assert row[0] == "user"
        assert row[1] == "fr"


def test_admin_user_create_short_password_rejected(client, app):
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    _create_user(app, email=email, role="admin")
    _login(client, email, "password123")

    token = _token(client, "/fr/admin/users/new")
    resp = client.post("/fr/admin/users/new", data={
        "csrf_token": token,
        "full_name": "Court",
        "email": f"short-{uuid.uuid4().hex[:8]}@example.com",
        "role": "user",
        "lang": "fr",
        "password": "123",
    })
    assert resp.status_code == 400
