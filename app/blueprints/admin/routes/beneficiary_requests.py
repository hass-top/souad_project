"""Demandes d'aide (bénéficiaires)."""
from flask import abort, flash, redirect, render_template, request, url_for

from app.blueprints.auth import safe_next, tr
from app.database.connection import execute, query

from ..blueprint import bp
from ..constants import REQUEST_STATUSES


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
