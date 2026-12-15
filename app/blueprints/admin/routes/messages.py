"""Messages de contact."""
from flask import flash, render_template, request

from app.blueprints.auth import tr
from app.database.connection import execute, query

from ..blueprint import bp
from ..helpers import back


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
