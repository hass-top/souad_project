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
        NOTIFY_EMAIL=os.getenv("NOTIFY_EMAIL"),
    )

    # Base de données : PostgreSQL requis via DATABASE_URL
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL doit être défini (PostgreSQL).")
    if database_url.strip().lower().startswith("sqlite"):
        raise RuntimeError("SQLite n'est plus supporté. Utilisez PostgreSQL (DATABASE_URL).")
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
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
    """Charge les schémas SQL bruts (tables non gérées par SQLAlchemy)."""
    import os

    base_dir = os.path.dirname(os.path.abspath(__file__))
    migrations_dir = os.path.join(base_dir, "database", "migrations")

    # Order matters: base schema, then auth/forms alterations
    sql_files = [
        os.path.join(migrations_dir, "schema.sql"),
        os.path.join(migrations_dir, "auth.sql"),
        os.path.join(migrations_dir, "forms.sql"),
    ]

    for sql_path in sql_files:
        if not os.path.exists(sql_path):
            continue
        with open(sql_path, "r", encoding="utf-8") as f:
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
                try:
                    db.session.execute(text(statement))
                except Exception:
                    db.session.rollback()
                    # Ignore errors for idempotent migrations on Postgres/SQLite differences
                    continue
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()

    # Seed initial data if settings table is empty (best-effort)
    seed_path = os.path.join(migrations_dir, "seed.sql")
    if os.path.exists(seed_path):
        try:
            row = db.session.execute(text("SELECT COUNT(*) AS c FROM settings"))
            count = row.scalar() or 0
        except Exception:
            db.session.rollback()
            count = 0
        if count == 0:
            with open(seed_path, "r", encoding="utf-8") as f:
                sql = f.read()
            cleaned_lines = []
            for line in sql.splitlines():
                stripped = line.strip()
                if stripped.startswith("--"):
                    continue
                cleaned_lines.append(line)
            cleaned_sql = "\n".join(cleaned_lines)
            for statement in cleaned_sql.split(";"):
                statement = statement.strip()
                if statement:
                    try:
                        db.session.execute(text(statement))
                    except Exception:
                        db.session.rollback()
                        continue
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()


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
