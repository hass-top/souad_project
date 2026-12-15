"""Espace d'administration : messages, bénévoles, utilisateurs, projets."""
from .blueprint import bp
from . import guard  # noqa: F401  (enregistre le before_request réservé aux admins)

# Importer les routes enregistre leurs vues sur le blueprint.
from .routes import (beneficiary_requests, dashboard, messages,  # noqa: E402,F401
                     projects, users, volunteers)

__all__ = ["bp"]
