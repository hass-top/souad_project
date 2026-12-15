"""Références uniques des demandes (BEN-2026-AB12CD, VOL-2026-...)."""
import secrets
from datetime import datetime

from app.database.connection import query

REF_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
REF_TABLES = {"BEN": "beneficiary_requests", "VOL": "volunteers"}


def new_reference(prefix):
    """Génère une référence unique du type BEN-2026-AB12CD."""
    table = REF_TABLES[prefix]
    while True:
        code = "".join(secrets.choice(REF_ALPHABET) for _ in range(6))
        ref = f"{prefix}-{datetime.now().year}-{code}"
        if not query(f"SELECT 1 FROM {table} WHERE reference = %s", (ref,), one=True):
            return ref
