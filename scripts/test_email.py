"""Send a real test notification through FormSubmit.

Usage:
    python scripts/test_email.py [recipient@example.com]

Reads NOTIFY_EMAIL from the environment/.env if no recipient is given.

Important: the first time an address is used, FormSubmit replies
    "This form needs Activation. We've sent you an email..."
and sends an "Activate Form" link to that inbox. Open it once, then run this
script again: the next run should answer "success":"true".
"""
import json
import os
import sys
import urllib.parse
import urllib.request

from dotenv import load_dotenv


def main() -> int:
    load_dotenv()
    recipient = sys.argv[1] if len(sys.argv) > 1 else os.getenv("NOTIFY_EMAIL", "")
    recipient = (recipient or "").strip()
    if not recipient:
        print("ERROR: no recipient. Pass one or set NOTIFY_EMAIL.")
        return 2

    payload = {
        "_subject": "NADA — Test de notification",
        "_template": "table",
        "_captcha": "false",
        "Type": "Test automatique",
        "Destinataire": recipient,
        "Message": "Si vous recevez cet e-mail, les notifications fonctionnent.",
    }
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(
        f"https://formsubmit.co/ajax/{recipient}",
        data=data,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120 Safari/537.36"
            ),
            "Origin": "https://souad-project.onrender.com",
            "Referer": "https://souad-project.onrender.com/",
        },
    )

    print(f"POST https://formsubmit.co/ajax/{recipient}")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            print(f"HTTP {resp.status}")
            print(body[:1000])
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__}: {exc}")
        return 1

    try:
        result = json.loads(body)
    except ValueError:
        result = {}

    if result.get("success") == "true":
        print("\nOK: FormSubmit accepted the notification. Check the inbox/spam.")
        return 0

    print("\nAction requise :")
    print("  FormSubmit demande une activation pour cette adresse.")
    print("  Ouvrez l'e-mail « Activate Form » envoyé à", recipient)
    print("  puis relancez ce script : il doit répondre success:true.")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
