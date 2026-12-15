"""NADA Flask - Auth blueprint package."""
from .blueprint import bp
from .config import EMAIL_RE, MIN_PASSWORD  # noqa: F401
from .decorators import admin_required, login_required  # noqa: F401
from .helpers import safe_next, tr  # noqa: F401

# Importer les routes enregistre leurs vues sur le blueprint.
from .routes import authentication, account  # noqa: F401,E402

__all__ = ["bp", "admin_required", "login_required", "EMAIL_RE", "MIN_PASSWORD", "safe_next", "tr"]