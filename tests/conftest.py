"""Test configuration and fixtures for the NADA Flask project.

Les tests ne touchent JAMAIS la base de production : ils exigent une base
PostgreSQL dédiée dont le nom contient « test » (ex. nada_test), fournie via
TEST_DATABASE_URL. En CI, le workflow démarre un service PostgreSQL.
"""
import os
import sys

# Ensure the project root is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

_DEFAULT_TEST_URL = "postgresql://postgres:postgres@localhost:5432/nada_test"

# Tables créées par les migrations SQL + le modèle SQLAlchemy.
_TABLES = (
    "users",
    "settings",
    "goals",
    "target_groups",
    "projects",
    "activities",
    "services",
    "contact_messages",
    "volunteers",
    "beneficiary_requests",
)
_TRUNCATE = "TRUNCATE TABLE " + ", ".join(_TABLES) + " RESTART IDENTITY CASCADE"


def _database_name(uri: str) -> str:
    """Extrait le nom de la base d'une URL SQLAlchemy/PostgreSQL."""
    return str(uri).split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1]


def _check_test_database(uri: str) -> None:
    name = _database_name(uri)
    if "test" not in name.lower():
        raise RuntimeError(
            f"Refus d'exécuter les tests sur la base {name!r} : "
            "TEST_DATABASE_URL doit pointer vers une base de test dédiée "
            "(le nom doit contenir « test »)."
        )


# Garde-fou avant même de créer l'application (les fixtures vident les tables).
_check_test_database(os.getenv("TEST_DATABASE_URL", _DEFAULT_TEST_URL))

from app import create_app  # noqa: E402


def _truncate_all() -> None:
    """Vide toutes les tables applicatives (schéma conservé)."""
    from app.extensions import db
    from sqlalchemy import text

    db.session.rollback()
    db.session.execute(text(_TRUNCATE))
    db.session.commit()


@pytest.fixture(scope="session")
def app():
    """Create the application once and initialize the schema once."""
    from app.config.settings import TestingConfig

    app = create_app(config_object=TestingConfig)
    _check_test_database(app.config["SQLALCHEMY_DATABASE_URI"])

    with app.app_context():
        from app.extensions import db

        db.create_all()
        yield app

    with app.app_context():
        _truncate_all()


@pytest.fixture(autouse=True)
def _clean_state(app):
    """Base vide et configuration neutre avant chaque test."""
    app.config["NOTIFY_EMAIL"] = None
    app.config["RESEND_API_KEY"] = None
    _truncate_all()
    yield


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()
