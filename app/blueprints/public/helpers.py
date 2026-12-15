"""Fonctions utilitaires partagées par les vues."""
from flask import g

from db import query


def settings():
    lang = g.lang
    return {r["key"]: r[f"value_{lang}"] for r in query("SELECT * FROM settings")}
