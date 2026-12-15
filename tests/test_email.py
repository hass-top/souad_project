"""Tests for the notification e-mail service (FormSubmit)."""
import urllib.parse
import json
from unittest.mock import MagicMock, patch

from app.services.email import notify_email


class _ImmediateThread:
    """Run the target synchronously so tests are deterministic."""

    def __init__(self, target=None, daemon=None, *args, **kwargs):
        self._target = target

    def start(self):
        if self._target:
            self._target()


def _fake_urlopen_factory(calls):
    class _Resp:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return b'{"success":"true"}'

    def fake_urlopen(req, timeout=None):
        calls.append(req)
        return _Resp()

    return fake_urlopen


def test_notify_email_noop_when_not_configured(app):
    app.config["NOTIFY_EMAIL"] = None
    calls = []
    with patch("app.services.email.urllib.request.urlopen", _fake_urlopen_factory(calls)), \
         patch("app.services.email.threading.Thread", _ImmediateThread):
        with app.app_context():
            notify_email("Sujet", {"Nom": "Ali"})
    assert calls == []


def test_notify_email_sends_formsubmit_request(app):
    app.config["NOTIFY_EMAIL"] = "souadkassem605@gmail.com"
    calls = []
    with patch("app.services.email.urllib.request.urlopen", _fake_urlopen_factory(calls)), \
         patch("app.services.email.threading.Thread", _ImmediateThread):
        with app.app_context():
            notify_email("NADA — Test", {
                "Nom": "Ali Test",
                "E-mail": "ali@example.com",
                "Message": "Bonjour",
                "Vide": "",
                "None": None,
            })

    assert len(calls) == 1
    req = calls[0]
    assert req.full_url == "https://formsubmit.co/ajax/souadkassem605@gmail.com"

    payload = urllib.parse.parse_qs(req.data.decode("utf-8"))
    assert payload["_subject"] == ["NADA — Test"]
    assert req.get_header("Origin") == "https://souad-project.onrender.com"
    assert req.get_header("Referer") == "https://souad-project.onrender.com/"
    assert payload["Nom"] == ["Ali Test"]
    assert payload["E-mail"] == ["ali@example.com"]
    # Empty/None values are not sent
    assert "Vide" not in payload
    assert "None" not in payload


def test_notify_email_uses_resend_when_configured(app):
    app.config["NOTIFY_EMAIL"] = "souadkassem605@gmail.com"
    app.config["RESEND_API_KEY"] = "re_test_123"
    app.config["MAIL_FROM"] = "NADA <noreply@nada.ma>"
    calls = []

    with patch("app.services.email.urllib.request.urlopen", _fake_urlopen_factory(calls)), \
         patch("app.services.email.threading.Thread", _ImmediateThread):
        with app.app_context():
            notify_email("Nouvelle demande", {
                "Nom": "<Ali>",
                "E-mail": "ali@example.com",
                "Message": "Bonjour & merci",
                "Vide": "",
            })

    assert len(calls) == 1
    req = calls[0]
    assert req.full_url == "https://api.resend.com/emails"
    assert req.get_header("Authorization") == "Bearer re_test_123"
    assert req.get_header("Content-type") == "application/json"

    body = json.loads(req.data.decode("utf-8"))
    assert body["from"] == "NADA <noreply@nada.ma>"
    assert body["to"] == ["souadkassem605@gmail.com"]
    assert body["subject"] == "Nouvelle demande"
    assert body["reply_to"] == "ali@example.com"
    # HTML échappé (pas d'injection) et champs vides ignorés
    assert "&lt;Ali&gt;" in body["html"]
    assert "Bonjour &amp; merci" in body["html"]
    assert "Vide" not in body["html"]


def test_notify_email_resend_swallows_errors(app):
    app.config["NOTIFY_EMAIL"] = "souadkassem605@gmail.com"
    app.config["RESEND_API_KEY"] = "re_test_123"

    def failing_urlopen(req, timeout=None):
        raise OSError("network down")

    with patch("app.services.email.urllib.request.urlopen", failing_urlopen), \
         patch("app.services.email.threading.Thread", _ImmediateThread):
        with app.app_context():
            # Must not raise
            notify_email("Sujet", {"Nom": "Ali"})


def test_notify_email_swallows_network_errors(app):
    app.config["NOTIFY_EMAIL"] = "souadkassem605@gmail.com"

    def failing_urlopen(req, timeout=None):
        raise OSError("network down")

    with patch("app.services.email.urllib.request.urlopen", failing_urlopen), \
         patch("app.services.email.threading.Thread", _ImmediateThread):
        with app.app_context():
            # Must not raise
            notify_email("Sujet", {"Nom": "Ali"})


def test_notify_email_is_called_by_contact_form(client, app):
    """End-to-end check: a successful contact POST reaches notify_email."""
    app.config["NOTIFY_EMAIL"] = "souadkassem605@gmail.com"

    resp = client.get("/fr/contact")
    html = resp.get_data(as_text=True)
    marker = 'name="csrf_token" value="'
    start = html.find(marker) + len(marker)
    token = html[start:html.find('"', start)]

    with patch("app.blueprints.public.pages.notify_email") as mock_notify:
        resp = client.post("/fr/contact", data={
            "csrf_token": token,
            "full_name": "Souad",
            "email": "souadkassem605@gmail.com",
            "phone": "0600000000",
            "subject": "Test notification",
            "message": "Ceci est un test.",
        }, follow_redirects=False)

    assert resp.status_code in (302, 303)
    mock_notify.assert_called_once()
    subject = mock_notify.call_args[0][0]
    fields = mock_notify.call_args[0][1]
    assert "contact" in subject.lower()
    assert fields["E-mail"] == "souadkassem605@gmail.com"
