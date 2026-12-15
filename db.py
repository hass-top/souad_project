"""Accès à la base PostgreSQL (une connexion par requête)."""
import os

import psycopg
from dotenv import load_dotenv
from flask import g
from psycopg.rows import dict_row

load_dotenv()

DB_URL = os.getenv("DATABASE_URL", "").strip()
DB = (
    dict(conninfo=DB_URL)
    if DB_URL
    else dict(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "nada"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "root"),
    )
)


def get_db():
    if "db" not in g:
        g.db = psycopg.connect(**DB, row_factory=dict_row)
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=None, one=False):
    with get_db().cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchone() if one else cur.fetchall()


def execute(sql, params=None, returning=False):
    db = get_db()
    with db.cursor() as cur:
        cur.execute(sql, params or ())
        row = cur.fetchone() if returning else None
    db.commit()
    return row
