"""Initialise la base PostgreSQL `nada`.

Usage :
  python init_db.py            -> RÉINITIALISATION COMPLÈTE (efface toutes les données !)
                                  puis schema.sql + seed.sql + auth.sql + admin
  python init_db.py --migrate  -> applique auth.sql + forms.sql (sans perte de données)
                                  et crée le compte admin s'il n'existe pas
"""
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql
from werkzeug.security import generate_password_hash

load_dotenv()

BASE = Path(__file__).parent / "database"
DB_URL = os.getenv("DATABASE_URL", "").strip()
CONN = dict(
    host=os.getenv("DB_HOST", "localhost"),
    port=os.getenv("DB_PORT", "5432"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", "root"),
)
DB_NAME = os.getenv("DB_NAME", "nada")


def connect(dbname=None, autocommit=False):
    """Connexion locale classique ou base hébergée via DATABASE_URL."""
    if DB_URL:
        return psycopg.connect(DB_URL, autocommit=autocommit)
    return psycopg.connect(dbname=dbname or DB_NAME, autocommit=autocommit, **CONN)


def create_database():
    if DB_URL:
        print("[ok] DATABASE_URL fournie : la base est gérée par l'hébergeur.")
        return
    with connect(dbname="postgres", autocommit=True) as conn:
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,)
        ).fetchone()
        if exists:
            print(f"[ok] La base '{DB_NAME}' existe déjà.")
        else:
            conn.execute(
                sql.SQL("CREATE DATABASE {} OWNER {} ENCODING 'UTF8' TEMPLATE template0").format(
                    sql.Identifier(DB_NAME), sql.Identifier(CONN["user"])
                )
            )
            print(f"[ok] Base '{DB_NAME}' créée.")


def run_scripts(names):
    with connect() as conn:
        for name in names:
            conn.execute((BASE / name).read_text(encoding="utf-8"))
            print(f"[ok] {name} exécuté.")
        conn.commit()


def ensure_admin():
    """Crée le premier admin à partir de ADMIN_EMAIL / ADMIN_PASSWORD (.env)."""
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "")
    with connect() as conn:
        if conn.execute("SELECT 1 FROM users WHERE role = 'admin'").fetchone():
            print("[ok] Un compte admin existe déjà.")
            return
        if not email or not password:
            print("[!] Aucun admin : définissez ADMIN_EMAIL et ADMIN_PASSWORD dans .env, "
                  "ou lancez : flask --app app create-admin")
            return
        conn.execute(
            """INSERT INTO users (full_name, email, password_hash, role)
               VALUES (%s, %s, %s, 'admin')
               ON CONFLICT (email) DO UPDATE SET role = 'admin'""",
            ("Administrateur", email, generate_password_hash(password)),
        )
        conn.commit()
        print(f"[ok] Compte admin créé : {email}")


if __name__ == "__main__":
    create_database()
    if "--migrate" in sys.argv:
        run_scripts(["auth.sql", "forms.sql"])
    else:
        if "--yes" not in sys.argv and not DB_URL:
            answer = input("Cela EFFACE toutes les données de la base. Continuer ? (oui/non) ")
            if answer.strip().lower() not in ("oui", "o", "yes", "y"):
                sys.exit("Annulé.")
        run_scripts(["schema.sql", "seed.sql", "auth.sql", "forms.sql"])
    ensure_admin()
    print("Base de données prête.")
