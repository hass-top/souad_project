"""NADA Flask - Email service."""
import threading
import urllib.parse
import urllib.request
from flask import current_app


def notify_email(subject, fields):
    """Send notification email via FormSubmit (no SMTP configuration required)."""
    notify_email_address = current_app.config.get("NOTIFY_EMAIL")
    if not notify_email_address:
        return

    payload = {"_subject": subject, "_template": "table", "_captcha": "false"}
    reply_to = fields.get("E-mail") or fields.get("Email")
    if reply_to:
        payload["_replyto"] = reply_to
    payload.update({k: str(v) for k, v in fields.items() if v not in (None, "")})
    data = urllib.parse.urlencode(payload).encode("utf-8")

    def send():
        req = urllib.request.Request(
            f"https://formsubmit.co/ajax/{notify_email_address}",
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (compatible; NADA-site/1.0)",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp.read()
        except Exception as exc:
            current_app.logger.warning(f"Notification e-mail non envoyée : {exc}")

    threading.Thread(target=send, daemon=True).start()