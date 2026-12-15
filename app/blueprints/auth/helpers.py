"""Petits utilitaires partagés."""
from flask import g

from app.translations import T


def tr(key):
    return T[g.lang][key]


def safe_next(target):
    """N'autorise que les redirections internes (évite les redirections ouvertes)."""
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return None
