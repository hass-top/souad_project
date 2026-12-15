"""Décorateurs de contrôle d'accès."""
from functools import wraps

from flask import abort, flash, g, redirect, request, url_for

from .helpers import tr


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not g.user:
            flash(tr("auth_login_first"), "error")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return f(*a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    @login_required
    def wrapper(*a, **kw):
        if g.user["role"] != "admin":
            abort(403)
        return f(*a, **kw)
    return wrapper
