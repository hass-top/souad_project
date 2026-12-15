"""NADA Flask - Notification e-mail service.

Deux fournisseurs :
- Resend (recommandé) dès que RESEND_API_KEY est défini ;
- FormSubmit en repli (aucune clé requise).

L'envoi est fait dans un thread pour ne jamais bloquer la requête HTTP.
"""
import functools
import html
import json
import threading
import urllib.error
import urllib.parse
import urllib.request

from flask import current_app

DEFAULT_FROM = "NADA <onboarding@resend.dev>"
DEFAULT_SITE_URL = "https://souad-project.onrender.com"


def notify_email(subject, fields):
    """Envoyer une notification par e-mail (Resend ou FormSubmit)."""
    to_address = current_app.config.get("NOTIFY_EMAIL")
    if not to_address:
        return

    # Référence réelle à l'application : le thread n'a pas de contexte Flask.
    app = current_app._get_current_object()
    api_key = current_app.config.get("RESEND_API_KEY")
    sender = current_app.config.get("MAIL_FROM") or DEFAULT_FROM
    site_url = (
        current_app.config.get("SITE_URL") or DEFAULT_SITE_URL
    ).rstrip("/")

    if api_key:
        target = functools.partial(
            _send_resend, app, api_key, sender, to_address, subject, fields
        )
    else:
        target = functools.partial(
            _send_formsubmit, app, to_address, site_url, subject, fields
        )

    threading.Thread(target=target, daemon=True).start()


def _reply_to(fields):
    return fields.get("E-mail") or fields.get("Email")


def _html_table(fields):
    """Rend les champs du formulaire sous forme de tableau HTML échappé."""
    rows = []
    for key, value in fields.items():
        if value in (None, ""):
            continue
        rows.append(
            "<tr>"
            "<th align='left' style='padding:8px 12px;background:#f3fbf5'>"
            f"{html.escape(str(key))}</th>"
            "<td style='padding:8px 12px'>"
            f"{html.escape(str(value))}</td>"
            "</tr>"
        )
    return (
        "<table cellspacing='0' cellpadding='0' "
        "style='border-collapse:collapse;font-family:system-ui,sans-serif'>"
        + "".join(rows)
        + "</table>"
    )


def _send_resend(app, api_key, sender, to_address, subject, fields):
    """Envoi via l'API Resend (https://resend.com/docs)."""
    payload = {
        "from": sender,
        "to": [to_address],
        "subject": subject,
        "html": _html_table(fields),
    }
    reply_to = _reply_to(fields)
    if reply_to:
        payload["reply_to"] = reply_to

    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; NADA-site/1.0)",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        app.logger.info("Notification envoyée via Resend : %s", body[:200])
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        app.logger.warning(
            "Resend a refusé la notification (%s) : %s", exc.code, detail
        )
    except Exception as exc:
        app.logger.warning("Notification Resend non envoyée : %s", exc)


def _send_formsubmit(app, to_address, site_url, subject, fields):
    """Envoi de repli via FormSubmit (sans clé API)."""
    payload = {"_subject": subject, "_template": "table", "_captcha": "false"}
    reply_to = _reply_to(fields)
    if reply_to:
        payload["_replyto"] = reply_to
    payload.update({k: str(v) for k, v in fields.items() if v not in (None, "")})
    data = urllib.parse.urlencode(payload).encode("utf-8")

    req = urllib.request.Request(
        f"https://formsubmit.co/ajax/{to_address}",
        data=data,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; NADA-site/1.0)",
            "Origin": site_url,
            "Referer": site_url + "/",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        app.logger.warning("Notification e-mail non envoyée : %s", exc)
        return

    try:
        result = json.loads(body)
    except ValueError:
        result = {}
    if str(result.get("success")).lower() != "true":
        # Cas typique : adresse pas encore activée chez FormSubmit.
        app.logger.warning(
            "FormSubmit a refusé la notification : %s",
            result.get("message", body[:200]),
        )
