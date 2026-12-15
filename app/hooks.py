"""i18n, sécurité, contexte des templates et gestion des erreurs."""
from datetime import datetime

import psycopg
from flask import abort, current_app, g, render_template, request, session, url_for

from app.blueprints.auth.security import check_csrf, csrf_token
from app.blueprints.auth.session_utils import load_user
from app.config.site_data import (PROJECT_LOGOS, PROJECT_PHOTOS, PROJECT_TEAM, SITE_CONTACT,
                                  SITE_OFFICE, SITE_PROJECT_LEADS, SITE_VIDEOS)
from app.translations import LANGS, T


# ------------------------------------------------------------------ i18n + sécurité
def pull_lang(_endpoint, values):
    g.lang = (values or {}).pop("lang", None) or session.get("lang", "ar")
    if g.lang not in LANGS:
        g.lang = "ar"
    session["lang"] = g.lang


def add_lang(endpoint, values):
    if "lang" not in values and current_app.url_map.is_endpoint_expecting(endpoint, "lang"):
        values["lang"] = g.get("lang", "ar")


def before():
    if request.endpoint == "static":
        return
    result = check_csrf()
    if result is not None:
        return result
    load_user()


def inject():
    lang = g.get("lang", "ar")

    def L(row, field):
        """Retourne row[field_<lang>]."""
        return row.get(f"{field}_{lang}") or row.get(f"{field}_ar", "")

    def switch_url():
        args = dict(request.view_args or {})
        args.update(request.args.to_dict())
        args["lang"] = T[lang]["other_lang"]
        try:
            return url_for(request.endpoint, **args)
        except Exception:
            return url_for("home", lang=args["lang"])

    return dict(t=T[lang], lang=lang, L=L, switch_url=switch_url,
                current_user=g.get("user"), csrf_token=csrf_token,
                project_photos=PROJECT_PHOTOS, project_logos=PROJECT_LOGOS,
                site_contact=SITE_CONTACT, site_office=SITE_OFFICE,
                site_project_leads=SITE_PROJECT_LEADS, site_videos=SITE_VIDEOS,
                project_team=PROJECT_TEAM,
                year=datetime.now().year)


# ------------------------------------------------------------------ erreurs
def forbidden(_e):
    g.lang = g.get("lang") if g.get("lang") in LANGS else "ar"
    return render_template("404.html", code=403), 403


def not_found(_e):
    if g.get("lang") not in LANGS:
        g.lang = "ar"
    return render_template("404.html"), 404


def db_down(e):
    current_app.logger.error("DB error: %s", e)
    g.lang = g.get("lang") if g.get("lang") in LANGS else "ar"
    return render_template("404.html", db_error=True), 503


def init_app(app):
    app.url_value_preprocessor(pull_lang)
    app.url_defaults(add_lang)
    app.before_request(before)
    app.context_processor(inject)
    app.errorhandler(403)(forbidden)
    app.errorhandler(404)(not_found)
    app.errorhandler(psycopg.OperationalError)(db_down)
