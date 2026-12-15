"""Routes initialization - NADA Association Website."""
from flask import Blueprint

# Main routes blueprint
main = Blueprint('main', __name__)

# Auth routes blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/<lang>')

# Admin routes blueprint
admin = Blueprint('admin', __name__, url_prefix='/<lang>/admin')