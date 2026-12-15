"""CSRF et protection anti force brute."""
import hmac
import secrets
import time
from collections import defaultdict

from flask import abort, request, session

from .config import MAX_FAILS, WINDOW

_fails = defaultdict(list)


# ---------------------------------------------------------------- CSRF
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not hmac.compare_digest(sent, session.get("_csrf", "")):
            abort(400)


# ------------------------------------------------------- force brute
def too_many_fails(ip):
    now = time.time()
    _fails[ip] = [t for t in _fails[ip] if now - t < WINDOW]
    return len(_fails[ip]) >= MAX_FAILS


def record_fail(ip):
    _fails[ip].append(time.time())


def clear_fails(ip):
    _fails.pop(ip, None)
