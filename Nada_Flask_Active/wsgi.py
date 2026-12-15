"""Point d'entrée WSGI pour l'hébergement (Gunicorn / Render / Railway)."""
from app import app

# Gunicorn utilise directement `app`.
application = app
