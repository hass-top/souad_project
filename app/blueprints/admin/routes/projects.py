"""Gestion des projets."""
from flask import abort, flash, redirect, render_template, request, url_for

from app.blueprints.auth import tr
from app.database.connection import execute, query

from ..blueprint import bp
from ..constants import COLOR_RE, ICONS, SLUG_RE
from ..helpers import back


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
