"""Point d'entrée WSGI pour l'hébergement (Gunicorn / Render / Railway)."""
from app import create_app

# Crée l'application avec la configuration par défaut
app = create_app()

# Gunicorn utilise directement `app`.
application = app
