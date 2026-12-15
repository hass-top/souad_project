"""Tableau de bord."""
from flask import render_template

from app.database.connection import query

from ..blueprint import bp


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
