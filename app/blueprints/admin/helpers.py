"""Utilitaires partagés par les routes d'administration."""
from flask import redirect, request, url_for

from app.blueprints.auth import safe_next


def back(default_endpoint):
    return redirect(safe_next(request.form.get("back")) or url_for(default_endpoint))
