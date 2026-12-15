"""Toutes les routes du blueprint admin sont réservées aux admins."""
from app.blueprints.auth import admin_required

from .blueprint import bp


@bp.before_request
@admin_required
def guard():
    """Toutes les routes de ce module sont réservées aux admins."""
