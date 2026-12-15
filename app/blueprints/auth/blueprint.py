"""Le blueprint est défini ici pour éviter les imports circulaires."""
from flask import Blueprint

bp = Blueprint("auth", __name__, url_prefix="/<lang>")
