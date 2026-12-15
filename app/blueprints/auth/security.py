"""CSRF et protection anti force brute."""
import hmac
import secrets
import time
from collections import defaultdict

from flask import flash, redirect, request, session, url_for

from .config import MAX_FAILS, WINDOW

_fails = defaultdict(list)


# ---------------------------------------------------------------- CSRF
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def check_csrf():
    try:
        if request.method != "POST":
            return None
    except Exception:
        return None
    sent = request.form.get("csrf_token", "") if hasattr(request, "form") else ""
    stored = session.get("_csrf", "")
    if not stored or not sent or not hmac.compare_digest(sent, stored):
        try:
            flash("Session expirée ou formulaire invalide. Veuillez réessayer.", "error")
        except Exception:
            pass
        ref = None
        try:
            ref = request.referrer
        except Exception:
            ref = None
        if ref:
            # Évite les redirections ouvertes : uniquement le même hôte.
            from urllib.parse import urlsplit

            if urlsplit(ref).netloc in ("", request.host):
                return redirect(ref)
        return redirect(url_for("root"))
    return None


# ------------------------------------------------------- force brute
def too_many_fails(ip):
    now = time.time()
    _fails[ip] = [t for t in _fails[ip] if now - t < WINDOW]
    return len(_fails[ip]) >= MAX_FAILS


def record_fail(ip):
    _fails[ip].append(time.time())


def clear_fails(ip):
    _fails.pop(ip, None)
