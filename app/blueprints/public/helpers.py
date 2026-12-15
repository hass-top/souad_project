"""Fonctions utilitaires partagées par les vues."""
from flask import g

from app.database.connection import query


def settings():
    lang = g.lang
    return {r["key"]: r[f"value_{lang}"] for r in query("SELECT * FROM settings")}
