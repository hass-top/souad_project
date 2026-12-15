"""Authentification (inscription, connexion, rôles) et espace membre."""
import hmac
import re
import secrets
import time
from collections import defaultdict
from functools import wraps

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from db import execute, query
from translations import T

bp = Blueprint("auth", __name__, url_prefix="/<lang>")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD = 8

# Anti force brute : 5 échecs max par IP sur 10 minutes
MAX_FAILS, WINDOW = 5, 600
_fails = defaultdict(list)


# ------------------------------------------------------------------ helpers
def tr(key):
    return T[g.lang][key]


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


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not g.user:
            flash(tr("auth_login_first"), "error")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return f(*a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    @login_required
    def wrapper(*a, **kw):
        if g.user["role"] != "admin":
            abort(403)
        return f(*a, **kw)
    return wrapper


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not hmac.compare_digest(sent, session.get("_csrf", "")):
            abort(400)


def safe_next(target):
    """N'autorise que les redirections internes (évite les redirections ouvertes)."""
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return None


def start_session(user):
    lang = g.lang
    session.clear()                      # nouvelle session = pas de fixation de session
    session["uid"] = user["id"]
    session["lang"] = lang
    session.permanent = True
    execute("UPDATE users SET last_login = NOW() WHERE id = %s", (user["id"],))


def too_many_fails(ip):
    now = time.time()
    _fails[ip] = [t for t in _fails[ip] if now - t < WINDOW]
    return len(_fails[ip]) >= MAX_FAILS


# ------------------------------------------------------------------ routes
@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("auth.account"))
    form = request.form
    if request.method == "POST":
        name = form.get("full_name", "").strip()
        email = form.get("email", "").strip().lower()
        phone = form.get("phone", "").strip()
        pwd, pwd2 = form.get("password", ""), form.get("password2", "")
        error = None
        if not name or not EMAIL_RE.match(email):
            error = tr("f_required")
        elif len(pwd) < MIN_PASSWORD:
            error = tr("auth_pwd_short")
        elif pwd != pwd2:
            error = tr("auth_pwd_mismatch")
        elif query("SELECT 1 FROM users WHERE email = %s", (email,), one=True):
            error = tr("auth_email_taken")
        if error:
            flash(error, "error")
            return render_template("auth/register.html", form=form), 400
        user = execute(
            """INSERT INTO users (full_name, email, phone, password_hash, lang)
               VALUES (%s, %s, %s, %s, %s) RETURNING *""",
            (name[:150], email[:150], phone[:40], generate_password_hash(pwd), g.lang),
            returning=True,
        )
        start_session(user)
        flash(tr("auth_welcome").format(name=user["full_name"]), "success")
        return redirect(url_for("auth.account"))
    return render_template("auth/register.html", form={})


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("auth.account"))
    nxt = safe_next(request.values.get("next"))
    if request.method == "POST":
        ip = request.remote_addr or "?"
        if too_many_fails(ip):
            flash(tr("auth_too_many"), "error")
            return render_template("auth/login.html", email="", next=nxt), 429
        email = request.form.get("email", "").strip().lower()
        user = query("SELECT * FROM users WHERE email = %s", (email,), one=True)
        if not user or not check_password_hash(user["password_hash"], request.form.get("password", "")):
            _fails[ip].append(time.time())
            flash(tr("auth_bad_login"), "error")
            return render_template("auth/login.html", email=email, next=nxt), 401
        if not user["is_active"]:
            flash(tr("auth_disabled"), "error")
            return render_template("auth/login.html", email=email, next=nxt), 403
        _fails.pop(ip, None)
        start_session(user)
        flash(tr("auth_welcome").format(name=user["full_name"]), "success")
        if nxt:
            return redirect(nxt)
        return redirect(url_for("admin.dashboard" if user["role"] == "admin" else "auth.account"))
    return render_template("auth/login.html", email="", next=nxt)


@bp.post("/logout")
def logout():
    lang = g.lang
    session.clear()
    session["lang"] = lang
    flash(tr("auth_logged_out"), "success")
    return redirect(url_for("home"))


@bp.route("/account")
@login_required
def account():
    uid = g.user["id"]
    return render_template(
        "auth/account.html",
        messages=query("SELECT * FROM contact_messages WHERE user_id = %s ORDER BY created_at DESC", (uid,)),
        applications=query(
            """SELECT v.*, p.title_ar, p.title_fr FROM volunteers v
               LEFT JOIN projects p ON p.id = v.project_id
               WHERE v.user_id = %s ORDER BY v.created_at DESC""", (uid,)),
    )


@bp.route("/account/settings", methods=["GET", "POST"])
@login_required
def settings():
    u = g.user
    if request.method == "POST":
        action = request.form.get("action")
        f = request.form
        if action == "profile":
            name = f.get("full_name", "").strip()
            lang = f.get("lang") if f.get("lang") in ("ar", "fr") else u["lang"]
            if not name:
                flash(tr("f_required"), "error")
            else:
                execute("UPDATE users SET full_name=%s, phone=%s, city=%s, lang=%s WHERE id=%s",
                        (name[:150], f.get("phone", "").strip()[:40],
                         f.get("city", "").strip()[:100], lang, u["id"]))
                flash(tr("auth_saved"), "success")
        elif action == "password":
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
        elif action == "delete":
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
        return redirect(url_for("auth.settings"))
    return render_template("auth/settings.html")


@bp.post("/account/applications/<int:vid>/cancel")
@login_required
def cancel_application(vid):
    execute("DELETE FROM volunteers WHERE id=%s AND user_id=%s AND status='pending'",
            (vid, g.user["id"]))
    flash(tr("auth_app_cancelled"), "success")
    return redirect(url_for("auth.account"))
