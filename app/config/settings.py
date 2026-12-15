"""NADA Flask - Configuration settings for Development, Testing, and Production."""

import os
from datetime import timedelta


class Config:
    """Base configuration."""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-nada-association")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600
    
    # Mail/notification settings
    NOTIFY_EMAIL = os.getenv("NOTIFY_EMAIL")
    RESEND_API_KEY = os.getenv("RESEND_API_KEY")
    MAIL_FROM = os.getenv("MAIL_FROM", "NADA <onboarding@resend.dev>")
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.example.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "True").lower() in ("true", "1", "yes")
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "no-reply@nada.ma")
    
    # Trust proxy
    TRUST_PROXY = os.getenv("TRUST_PROXY", "0") == "1"
    
    # Admin settings
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@nada.ma")
    MIN_PASSWORD_LENGTH = 6


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/nada_dev"
    )
    MAIL_SUPPRESS = False


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/nada_test",
    )
    WTF_CSRF_ENABLED = False
    MAIL_SUPPRESS = True  # Don't send emails during testing


class ProductionConfig(Config):
    """Production configuration.

    La présence de DATABASE_URL est vérifiée par create_app() : ne pas lever
    d'exception à l'import du module (sinon `app.config` devient inutilisable
    quand on importe uniquement TestingConfig, par exemple sous pytest).
    """
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    MAIL_SUPPRESS = False