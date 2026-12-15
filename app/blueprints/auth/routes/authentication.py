"""Inscription, connexion, déconnexion."""
from flask import flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app.database.connection import execute, query

from ..blueprint import bp
from ..config import EMAIL_RE, MIN_PASSWORD
from ..helpers import safe_next, tr
from ..security import clear_fails, record_fail, too_many_fails
from ..session_utils import start_session


def _generate_confirmation_token(user):
    """Generate a confirmation token for a user."""
    s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return s.dumps(user.email, salt="email-confirmation")


def _confirm_token(token):
    """Verify a confirmation token and return the email if valid."""
    s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        email = s.loads(token, salt="email-confirmation")
        return email
    except (BadSignature, SignatureExpired):
        return None


def _validate_registration(name, email, pwd, pwd2):
    """Retourne un message d'erreur traduit, ou None si tout est valide."""
    if not name or not EMAIL_RE.match(email):
        return tr("f_required")
    if len(pwd) < MIN_PASSWORD:
        return tr("auth_pwd_short")
    if pwd != pwd2:
        return tr("auth_pwd_mismatch")
    if query("SELECT 1 FROM users WHERE email = %s", (email,), one=True):
        return tr("auth_email_taken")
    return None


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
        error = _validate_registration(name, email, pwd, pwd2)
        if error:
            flash(error, "error")
            return render_template("auth/register.html", form=form), 400
        user = execute(
            """INSERT INTO users (full_name, email, phone, password_hash, role, lang, created_at)
               VALUES (%s, %s, %s, %s, 'user', %s, NOW()) RETURNING *""",
            (name[:150], email[:150], phone[:40], generate_password_hash(pwd), g.lang),
            returning=True,
            one=True,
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
            record_fail(ip)
            flash(tr("auth_bad_login"), "error")
            return render_template("auth/login.html", email=email, next=nxt), 401
        if not user["is_active"]:
            flash(tr("auth_disabled"), "error")
            return render_template("auth/login.html", email=email, next=nxt), 403
        clear_fails(ip)
        start_session(user)
        flash(tr("auth_welcome").format(name=user["full_name"]), "success")
        if nxt:
            # Do not send non-admin users into admin pages via a crafted next URL
            if "/admin" in nxt and user.get("role") != "admin":
                return redirect(url_for("auth.account"))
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
