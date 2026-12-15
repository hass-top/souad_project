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
        RESEND_API_KEY=os.getenv("RESEND_API_KEY"),
        MAIL_FROM=os.getenv("MAIL_FROM") or "NADA <onboarding@resend.dev>",
        SITE_URL=os.getenv("SITE_URL", "https://souad-project.onrender.com"),
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Surcharge optionnelle (tests, autre environnement)
    if isinstance(config_object, dict):
        app.config.update(config_object)
    elif config_object:
        app.config.from_object(config_object)  # str "app.config.settings" ou objet

    # Base de données : PostgreSQL requis (config explicite ou DATABASE_URL)
    database_url = app.config.get("SQLALCHEMY_DATABASE_URI") or os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL doit être défini (PostgreSQL).")
    if str(database_url).strip().lower().startswith("sqlite"):
        raise RuntimeError("SQLite n'est plus supporté. Utilisez PostgreSQL (DATABASE_URL).")
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url

    if os.getenv("TRUST_PROXY", "0") == "1" or app.config.get("TRUST_PROXY"):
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

    # Schéma SQL canonique d'abord (défauts serveur, contraintes), puis les
    # tables éventuellement manquantes du modèle SQLAlchemy.
    with app.app_context():
        _load_schema(app)
        db.create_all()

    from app.database.connection import close_db
    app.teardown_appcontext(close_db)


def _split_sql(sql):
    """Découpe un script SQL en instructions, en respectant les blocs $$ ... $$."""
    statements = []
    buf = []
    in_dollar = False
    i = 0
    while i < len(sql):
        if sql.startswith("$$", i):
            in_dollar = not in_dollar
            buf.append("$$")
            i += 2
            continue
        ch = sql[i]
        if ch == ";" and not in_dollar:
            statements.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return [s for s in statements if s]


def _run_sql_file(app, sql_path):
    """Exécute un fichier SQL instruction par instruction (idempotent)."""
    if not os.path.exists(sql_path):
        return
    with open(sql_path, "r", encoding="utf-8") as f:
        sql = f.read()
    for statement in _split_sql(sql):
        try:
            db.session.execute(text(statement))
            db.session.commit()
        except Exception as exc:
            db.session.rollback()
            app.logger.debug("Instruction ignorée (%s): %s",
                             os.path.basename(sql_path), exc)


def _load_schema(app):
    """Crée les tables SQL brutes (non gérées par SQLAlchemy).

    Tous les scripts sont idempotents : ils peuvent être rejoués à chaque
    démarrage sans supprimer ni écraser les données existantes.
    """
    migrations_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "database", "migrations"
    )

    for name in ("schema.sql", "auth.sql", "forms.sql"):
        _run_sql_file(app, os.path.join(migrations_dir, name))

    # Seed initial data if settings table is empty (best-effort)
    seed_path = os.path.join(migrations_dir, "seed.sql")
    if os.path.exists(seed_path):
        try:
            count = db.session.execute(text("SELECT COUNT(*) FROM settings")).scalar() or 0
        except Exception:
            db.session.rollback()
            count = 0
        if count == 0:
            _run_sql_file(app, seed_path)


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
