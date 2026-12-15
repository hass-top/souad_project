"""Site web de l'Association NADA - Flask + PostgreSQL (arabe / français).

Application factory : create_app() peut recevoir une configuration de test
(chemin de module, objet ou dict) qui surcharge les valeurs par défaut.
"""
import os
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask
from sqlalchemy import text

from app.extensions import init_extensions, login_manager, db
from app.models.user import User


def create_app(config_object=None):
    """Application factory function."""
    load_dotenv()

    app = Flask(__name__)  # trouve app/templates et app/static

    # Valeurs par défaut (identiques à l'ancien app.py)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    )

    # Base de données : utiliser DATABASE_URL si défini, sinon SQLite par défaut
    app.config.setdefault(
        "SQLALCHEMY_DATABASE_URI",
        os.getenv("DATABASE_URL", "sqlite:///nada.db"),
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Surcharge optionnelle (tests, autre environnement)
    if isinstance(config_object, dict):
        app.config.update(config_object)
    elif config_object:
        app.config.from_object(config_object)  # str "app.config.settings" ou objet

    if os.getenv("TRUST_PROXY", "0") == "1":
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

    register_extensions(app)
    register_blueprints(app)
    register_hooks(app)
    register_views(app)
    register_commands(app)

    return app


def register_extensions(app):
    """Initialise toutes les extensions Flask avec l'application."""
    init_extensions(app)

    # Configure Flask-Login user loader
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Créer toutes les tables (modèles SQLAlchemy + schéma SQL brut)
    with app.app_context():
        db.create_all()
        _load_schema(app)

    from app.database.connection import close_db
    app.teardown_appcontext(close_db)


def _load_schema(app):
    """Charge le schéma SQL brut pour les tables non gérées par SQLAlchemy."""
    import os

    schema_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schema.sql")
    if os.path.exists(schema_path):
        with open(schema_path, "r", encoding="utf-8") as f:
            sql = f.read()
        # Remove full-line comments before splitting
        cleaned_lines = []
        for line in sql.splitlines():
            stripped = line.strip()
            if stripped.startswith("--"):
                continue
            cleaned_lines.append(line)
        cleaned_sql = "\n".join(cleaned_lines)
        # Split on semicolons and execute each statement
        for statement in cleaned_sql.split(";"):
            statement = statement.strip()
            if statement:
                db.session.execute(text(statement))
        db.session.commit()


def register_blueprints(app):
    """Blueprints avec préfixe /<lang> (auth, admin)."""
    from app.blueprints import admin, auth

    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)


def register_hooks(app):
    """i18n, CSRF/utilisateur, context processor et gestionnaires d'erreurs."""
    from app import hooks

    hooks.init_app(app)


def register_views(app):
    """Pages publiques (endpoints inchangés : home, about, track...)."""
    from app.blueprints import public

    public.register_views(app)
    public.register_forms(app)


def register_commands(app):
    """Commandes CLI (flask create-admin)."""
    from app import commands

    commands.register(app)
