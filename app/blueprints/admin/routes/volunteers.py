"""Bénévoles et adhésions."""
from flask import abort, flash, render_template, request

from app.blueprints.auth import tr
from app.database.connection import execute, query

from ..blueprint import bp
from ..constants import STATUSES
from ..helpers import back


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
