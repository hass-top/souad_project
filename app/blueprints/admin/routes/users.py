"""Gestion des utilisateurs."""
from flask import abort, flash, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from app.blueprints.auth import EMAIL_RE, MIN_PASSWORD, tr
from app.database.connection import execute, query

from ..blueprint import bp
from ..helpers import back


@bp.route("/users")
def users():
    q = request.args.get("q", "").strip()
    sql = """SELECT u.*,
               (SELECT COUNT(*) FROM contact_messages m WHERE m.user_id = u.id) AS n_messages,
               (SELECT COUNT(*) FROM volunteers v WHERE v.user_id = u.id)       AS n_apps
             FROM users u"""
    params = ()
    if q:
        sql += " WHERE u.full_name ILIKE %s OR u.email ILIKE %s"
        params = (f"%{q}%", f"%{q}%")
    return render_template("admin/users.html", q=q,
                           users=query(sql + " ORDER BY u.created_at DESC", params))


@bp.route("/users/new", methods=["GET", "POST"])
def user_new():
    form = request.form
    if request.method == "POST":
        name = form.get("full_name", "").strip()
        email = form.get("email", "").strip().lower()
        pwd = form.get("password", "")
        # 🔒 SECURITY: All new users created as regular users only - no admin role option
        role = "user"
        lang = form.get("lang") if form.get("lang") in ("ar", "fr") else g.lang
        error = None
        if not name or not EMAIL_RE.match(email):
            error = tr("f_required")
        elif len(pwd) < MIN_PASSWORD:
            error = tr("auth_pwd_short")
        elif query("SELECT 1 FROM users WHERE email = %s", (email,), one=True):
            error = tr("auth_email_taken")
        if error:
            flash(error, "error")
            return render_template("admin/user_form.html", form=form), 400
        execute(
            """INSERT INTO users (full_name, email, phone, city, password_hash, role, lang)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (name[:150], email[:150], form.get("phone", "").strip()[:40],
             form.get("city", "").strip()[:100], generate_password_hash(pwd), role, lang),
        )
        flash(tr("adm_user_created").format(email=email), "success")
        return redirect(url_for("admin.users"))
    return render_template("admin/user_form.html", form={"role": "user", "lang": g.lang})


def _other_user(uid):
    """Empêche l'admin de se modifier lui-même (évite de se bloquer dehors)."""
    if uid == g.user["id"]:
        flash(tr("adm_not_self"), "error")
        return None
    user = query("SELECT * FROM users WHERE id = %s", (uid,), one=True)
    if not user:
        abort(404)
    return user


@bp.post("/users/<int:uid>/role")
def user_role(uid):
    if _other_user(uid):
        role = request.form.get("role")
        if role not in ("user", "admin"):
            abort(400)
        execute("UPDATE users SET role = %s WHERE id = %s", (role, uid))
        flash(tr("auth_saved"), "success")
    return back("admin.users")


@bp.post("/users/<int:uid>/toggle")
def user_toggle(uid):
    if _other_user(uid):
        execute("UPDATE users SET is_active = NOT is_active WHERE id = %s", (uid,))
        flash(tr("auth_saved"), "success")
    return back("admin.users")


@bp.post("/users/<int:uid>/delete")
def user_delete(uid):
    if _other_user(uid):
        execute("DELETE FROM users WHERE id = %s", (uid,))
        flash(tr("adm_deleted"), "success")
    return back("admin.users")
