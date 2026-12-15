"""Email service for NADA Association Website."""
import urllib.parse
import urllib.request
from extensions import mail
from flask import current_app


def notify_email(subject, fields):
    """
    Notify the association via FormSubmit (no SMTP configuration needed).
    Sends an email notification when forms are submitted.
    """
    from extensions import app
    
    notify_email_addr = current_app.config.get('NOTIFY_EMAIL', 'souadkassem605@gmail.com')
    if not notify_email_addr:
        current_app.logger.warning("NOTIFY_EMAIL not configured, skipping email notification")
        return
    
    payload = {"_subject": subject, "_template": "table", "_captcha": "false"}
    payload.update({k: str(v) for k, v in fields.items() if v not in (None, "")})
    data = urllib.parse.urlencode(payload).encode("utf-8")
    
    def send():
        try:
            req = urllib.request.Request(
                f"https://formsubmit.co/ajax/{notify_email_addr}",
                data=data,
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Accept": "application/json",
                    "User-Agent": "Mozilla/5.0 (compatible; NADA-site/1.0)",
                },
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp.read()
        except Exception as exc:
            current_app.logger.warning("Notification email non envoyée : %s", exc)
    
    import threading
    threading.Thread(target=send, daemon=True).start()