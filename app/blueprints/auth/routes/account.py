"""Espace membre : tableau de bord, paramètres, candidatures."""
from flask import flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app.database.connection import execute, query

from ..blueprint import bp
from ..config import MIN_PASSWORD
from ..decorators import login_required
from ..helpers import tr


@bp.route("/account")
@login_required
def account():
    # Redirect admins to dashboard instead of account page
    if g.user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    
    uid = g.user["id"]
    return render_template(
        "auth/account.html",
        messages=query("SELECT * FROM contact_messages WHERE user_id = %s ORDER BY created_at DESC", (uid,)),
        applications=query(
            """SELECT v.*, p.title_ar, p.title_fr FROM volunteers v
               LEFT JOIN projects p ON p.id = v.project_id
               WHERE v.user_id = %s ORDER BY v.created_at DESC""", (uid,)),
    )


# ------------------------------------------------- actions des paramètres
# Chaque action reçoit (user, form) et retourne une réponse Flask à renvoyer
# immédiatement, ou None pour revenir sur la page des paramètres.
def _update_profile(u, f):
    name = f.get("full_name", "").strip()
    lang = f.get("lang") if f.get("lang") in ("ar", "fr") else u["lang"]
    if not name:
        flash(tr("f_required"), "error")
    else:
        execute("UPDATE users SET full_name=%s, phone=%s, city=%s, lang=%s WHERE id=%s",
                (name[:150], f.get("phone", "").strip()[:40],
                 f.get("city", "").strip()[:100], lang, u["id"]))
        flash(tr("auth_saved"), "success")


def _change_password(u, f):
    new = f.get("new_password", "")
    if not check_password_hash(u["password_hash"], f.get("current_password", "")):
        flash(tr("auth_bad_current"), "error")
    elif len(new) < MIN_PASSWORD:
        flash(tr("auth_pwd_short"), "error")
    elif new != f.get("new_password2", ""):
        flash(tr("auth_pwd_mismatch"), "error")
    else:
        execute("UPDATE users SET password_hash=%s WHERE id=%s",
                (generate_password_hash(new), u["id"]))
        flash(tr("auth_pwd_changed"), "success")


def _delete_account(u, f):
    if not check_password_hash(u["password_hash"], f.get("confirm_password", "")):
        flash(tr("auth_bad_current"), "error")
    elif u["role"] == "admin" and query(
            "SELECT COUNT(*) AS n FROM users WHERE role='admin' AND is_active", one=True)["n"] <= 1:
        flash(tr("auth_last_admin"), "error")
    else:
        execute("DELETE FROM users WHERE id=%s", (u["id"],))
        lang = g.lang
        session.clear()
        session["lang"] = lang
        flash(tr("auth_deleted"), "success")
        return redirect(url_for("home"))


_SETTINGS_ACTIONS = {
    "profile": _update_profile,
    "password": _change_password,
    "delete": _delete_account,
}


@bp.route("/account/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        handler = _SETTINGS_ACTIONS.get(request.form.get("action"))
        if handler:
            response = handler(g.user, request.form)
            if response is not None:
                return response
        return redirect(url_for("auth.settings"))
    return render_template("auth/settings.html")


@bp.post("/account/applications/<int:vid>/cancel")
@login_required
def cancel_application(vid):
    execute("DELETE FROM volunteers WHERE id=%s AND user_id=%s AND status='pending'",
            (vid, g.user["id"]))
    flash(tr("auth_app_cancelled"), "success")
    return redirect(url_for("auth.account"))
