"""Commandes CLI (flask create-admin)."""
import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from app.blueprints.auth.config import EMAIL_RE, MIN_PASSWORD
from app.database.connection import execute


@click.command("create-admin")
@click.option("--email", prompt=True)
@click.option("--name", prompt="Nom complet", default="Administrateur")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
@with_appcontext
def create_admin(email, name, password):
    """Crée (ou promeut) un compte administrateur."""
    email = email.strip().lower()
    if not EMAIL_RE.match(email) or len(password) < MIN_PASSWORD:
        raise click.BadParameter(f"E-mail invalide ou mot de passe < {auth.MIN_PASSWORD} caractères.")
    execute(
        """INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, 'admin')
           ON CONFLICT (email) DO UPDATE SET role = 'admin', password_hash = EXCLUDED.password_hash,
                                             is_active = TRUE""",
        (name, email, generate_password_hash(password)),
    )
    click.echo(f"Admin prêt : {email}")


def register(app):
    app.cli.add_command(create_admin)
