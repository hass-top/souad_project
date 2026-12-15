"""Espace d'administration : messages, bénévoles, utilisateurs, projets."""
import re

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from werkzeug.security import generate_password_hash

from auth import EMAIL_RE, MIN_PASSWORD, admin_required, safe_next, tr
from db import execute, query

bp = Blueprint("admin", __name__, url_prefix="/<lang>/admin")

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
ICONS = ["heart", "child", "woman", "grad", "home", "users", "family", "book", "compass",
         "rise", "link", "pen", "chip", "chat", "moon", "hand", "star", "pin", "mail", "globe"]
STATUSES = ("pending", "accepted", "rejected")
REQUEST_STATUSES = ("new", "studying", "accepted", "rejected")


@bp.before_request
@admin_required
def guard():
    """Toutes les routes de ce module sont réservées aux admins."""


def back(default_endpoint):
    return redirect(safe_next(request.form.get("back")) or url_for(default_endpoint))


# ------------------------------------------------------------------ tableau de bord
@bp.route("")
def dashboard():
    counts = query("""SELECT
        (SELECT COUNT(*) FROM users)                                   AS users,
        (SELECT COUNT(*) FROM users WHERE role = 'admin')              AS admins,
        (SELECT COUNT(*) FROM contact_messages WHERE NOT is_read)      AS unread,
        (SELECT COUNT(*) FROM contact_messages)                        AS messages,
        (SELECT COUNT(*) FROM volunteers WHERE status = 'pending')     AS pending,
        (SELECT COUNT(*) FROM volunteers)                              AS volunteers,
        (SELECT COUNT(*) FROM projects WHERE is_active)                AS active_projects,
        (SELECT COUNT(*) FROM projects)                                AS projects,
        (SELECT COUNT(*) FROM beneficiary_requests WHERE status = 'new') AS new_requests,
        (SELECT COUNT(*) FROM beneficiary_requests)                    AS requests""", one=True)
    return render_template(
        "admin/dashboard.html", c=counts,
        last_messages=query("SELECT * FROM contact_messages ORDER BY created_at DESC LIMIT 5"),
        last_requests=query("""SELECT r.*, g.name_ar AS group_ar, g.name_fr AS group_fr
                               FROM beneficiary_requests r
                               LEFT JOIN target_groups g ON g.id = r.target_group_id
                               ORDER BY r.created_at DESC LIMIT 5"""),
        last_volunteers=query("""SELECT v.*, p.title_ar, p.title_fr FROM volunteers v
                                 LEFT JOIN projects p ON p.id = v.project_id
                                 WHERE v.status = 'pending' ORDER BY v.created_at DESC LIMIT 5"""),
    )


# ------------------------------------------------------------------ messages
@bp.route("/messages")
def messages():
    only_unread = request.args.get("filter") == "unread"
    sql = "SELECT * FROM contact_messages"
    if only_unread:
        sql += " WHERE NOT is_read"
    return render_template("admin/messages.html", only_unread=only_unread,
                           messages=query(sql + " ORDER BY created_at DESC"))


@bp.post("/messages/<int:mid>/read")
def message_read(mid):
    execute("UPDATE contact_messages SET is_read = NOT is_read WHERE id = %s", (mid,))
    return back("admin.messages")


@bp.post("/messages/<int:mid>/reply")
def message_reply(mid):
    reply = request.form.get("reply", "").strip()
    if not reply:
        flash(tr("f_required"), "error")
    else:
        execute("""UPDATE contact_messages SET reply = %s, replied_at = NOW(), is_read = TRUE
                   WHERE id = %s""", (reply, mid))
        flash(tr("adm_reply_saved"), "success")
    return back("admin.messages")


@bp.post("/messages/<int:mid>/delete")
def message_delete(mid):
    execute("DELETE FROM contact_messages WHERE id = %s", (mid,))
    flash(tr("adm_deleted"), "success")
    return back("admin.messages")


# ------------------------------------------------------------------ demandes d'aide
@bp.route("/requests")
def requests_list():
    status = request.args.get("status")
    q = request.args.get("q", "").strip()
    sql = """SELECT r.*, g.name_ar AS group_ar, g.name_fr AS group_fr
             FROM beneficiary_requests r
             LEFT JOIN target_groups g ON g.id = r.target_group_id"""
    where, params = [], []
    if status in REQUEST_STATUSES:
        where.append("r.status = %s")
        params.append(status)
    if q:
        where.append("(r.full_name ILIKE %s OR r.phone ILIKE %s OR r.reference ILIKE %s)")
        params += [f"%{q}%"] * 3
    if where:
        sql += " WHERE " + " AND ".join(where)
    return render_template(
        "admin/requests.html", status=status, statuses=REQUEST_STATUSES, q=q,
        requests=query(sql + " ORDER BY r.created_at DESC", tuple(params)),
    )


@bp.route("/requests/<int:rid>")
def request_detail(rid):
    r = query(
        """SELECT r.*, g.name_ar AS group_ar, g.name_fr AS group_fr
           FROM beneficiary_requests r
           LEFT JOIN target_groups g ON g.id = r.target_group_id
           WHERE r.id = %s""", (rid,), one=True)
    if not r:
        abort(404)
    return render_template("admin/request_detail.html", r=r, statuses=REQUEST_STATUSES)


@bp.post("/requests/<int:rid>/status")
def request_status(rid):
    status = request.form.get("status")
    if status not in REQUEST_STATUSES:
        abort(400)
    execute("UPDATE beneficiary_requests SET status = %s, updated_at = NOW() WHERE id = %s",
            (status, rid))
    flash(tr("auth_saved"), "success")
    return redirect(safe_next(request.form.get("back")) or url_for("admin.request_detail", rid=rid))


@bp.post("/requests/<int:rid>/notes")
def request_notes(rid):
    notes = request.form.get("admin_notes", "").strip()
    execute("UPDATE beneficiary_requests SET admin_notes = %s, updated_at = NOW() WHERE id = %s",
            (notes or None, rid))
    flash(tr("adm_notes_saved"), "success")
    return redirect(url_for("admin.request_detail", rid=rid))


@bp.post("/requests/<int:rid>/delete")
def request_delete(rid):
    execute("DELETE FROM beneficiary_requests WHERE id = %s", (rid,))
    flash(tr("adm_deleted"), "success")
    return redirect(url_for("admin.requests_list"))


# ------------------------------------------------------------------ bénévoles
@bp.route("/volunteers")
def volunteers():
    status = request.args.get("status")
    sql = """SELECT v.*, p.title_ar, p.title_fr FROM volunteers v
             LEFT JOIN projects p ON p.id = v.project_id"""
    params = ()
    if status in STATUSES:
        sql += " WHERE v.status = %s"
        params = (status,)
    return render_template("admin/volunteers.html", status=status, statuses=STATUSES,
                           volunteers=query(sql + " ORDER BY v.created_at DESC", params))


@bp.post("/volunteers/<int:vid>/status")
def volunteer_status(vid):
    status = request.form.get("status")
    if status not in STATUSES:
        abort(400)
    execute("UPDATE volunteers SET status = %s, updated_at = NOW() WHERE id = %s", (status, vid))
    flash(tr("auth_saved"), "success")
    return back("admin.volunteers")


@bp.post("/volunteers/<int:vid>/delete")
def volunteer_delete(vid):
    execute("DELETE FROM volunteers WHERE id = %s", (vid,))
    flash(tr("adm_deleted"), "success")
    return back("admin.volunteers")


# ------------------------------------------------------------------ utilisateurs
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
        role = form.get("role") if form.get("role") in ("user", "admin") else "user"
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


# ------------------------------------------------------------------ projets
@bp.route("/projects")
def projects():
    return render_template("admin/projects.html", projects=query(
        """SELECT p.*, (SELECT COUNT(*) FROM volunteers v WHERE v.project_id = p.id) AS n_apps
           FROM projects p ORDER BY position, id"""))


def _project_from_form(f):
    data = {k: f.get(k, "").strip() for k in
            ("slug", "title_ar", "title_fr", "description_ar", "description_fr", "icon", "color")}
    data["slug"] = data["slug"].lower()
    data["position"] = int(f.get("position") or 0) if (f.get("position") or "0").lstrip("-").isdigit() else 0
    data["is_active"] = f.get("is_active") == "on"
    if data["icon"] not in ICONS:
        data["icon"] = "heart"
    if not COLOR_RE.match(data["color"]):
        data["color"] = "#1f9d55"
    ok = SLUG_RE.match(data["slug"]) and all(
        data[k] for k in ("title_ar", "title_fr", "description_ar", "description_fr"))
    return data, bool(ok)


@bp.route("/projects/new", methods=["GET", "POST"])
@bp.route("/projects/<int:pid>/edit", methods=["GET", "POST"])
def project_form(pid=None):
    project = None
    if pid is not None:
        project = query("SELECT * FROM projects WHERE id = %s", (pid,), one=True)
        if not project:
            abort(404)
    if request.method == "POST":
        data, ok = _project_from_form(request.form)
        clash = query("SELECT id FROM projects WHERE slug = %s AND id <> %s",
                      (data["slug"], pid or 0), one=True)
        if not ok or clash:
            flash(tr("adm_slug_taken") if clash else tr("f_required"), "error")
            return render_template("admin/project_form.html", p=data, pid=pid, icons=ICONS), 400
        cols = ("slug", "title_ar", "title_fr", "description_ar", "description_fr",
                "icon", "color", "position", "is_active")
        values = tuple(data[c] for c in cols)
        if pid is None:
            execute(f"INSERT INTO projects ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})", values)
        else:
            execute(f"UPDATE projects SET {', '.join(c + ' = %s' for c in cols)} WHERE id = %s", values + (pid,))
        flash(tr("auth_saved"), "success")
        return redirect(url_for("admin.projects"))
    blank = {"icon": "heart", "color": "#1f9d55", "position": 0, "is_active": True}
    return render_template("admin/project_form.html", p=project or blank, pid=pid, icons=ICONS)


@bp.post("/projects/<int:pid>/toggle")
def project_toggle(pid):
    execute("UPDATE projects SET is_active = NOT is_active WHERE id = %s", (pid,))
    return back("admin.projects")


@bp.post("/projects/<int:pid>/delete")
def project_delete(pid):
    execute("DELETE FROM projects WHERE id = %s", (pid,))
    flash(tr("adm_deleted"), "success")
    return back("admin.projects")
