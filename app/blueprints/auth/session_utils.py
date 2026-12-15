"""Gestion de la session et de l'utilisateur courant."""
from flask import g, session

from app.database.connection import execute, query


def load_user():
    """Charge l'utilisateur connecté dans g.user (appelé avant chaque requête)."""
    g.user = None
    uid = session.get("uid")
    if uid is None:
        return
    user = query("SELECT * FROM users WHERE id = %s", (uid,), one=True)
    if user and user["is_active"]:
        g.user = user
    else:
        session.pop("uid", None)  # compte supprimé ou désactivé : déconnexion


def start_session(user):
    lang = g.lang
    session.clear()                      # nouvelle session = pas de fixation de session
    session["uid"] = user["id"]
    session["lang"] = lang
    session.permanent = True
    execute("UPDATE users SET last_login = NOW() WHERE id = %s", (user["id"],))
