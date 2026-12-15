"""NADA Flask - Safe database initialization script."""
import click
from flask import current_app
from flask.cli import with_appcontext
from extensions import db
from models.user import User


@click.command("init-db")
@with_appcontext
def init_db_command():
    """Clear existing data and create new tables."""
    with current_app.app_context():
        db.create_all()
        click.echo("Database tables created.")


@click.command("create-admin")
@click.option("--email", prompt=True, help="Admin email address")
@click.option("--name", prompt=True, help="Admin full name")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True, help="Admin password")
@with_appcontext
def create_admin_command(email, name, password):
    """Create an admin user."""
    from werkzeug.security import generate_password_hash
    
    email = email.strip().lower()
    if not email or not (2 <= len(password) >= 6):
        click.echo("Invalid email or password too short (minimum 6 characters).")
        return
    
    # Check if user already exists
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        if existing_user.role != "admin":
            existing_user.role = "admin"
            existing_user.password_hash = generate_password_hash(password)
            db.session.commit()
            click.echo(f"User {email} promoted to admin.")
        else:
            click.echo(f"User {email} is already an admin.")
        return
    
    # Create new admin user
    from extensions import app as application
    admin_user = User(
        full_name=name,
        email=email,
        password_hash=generate_password_hash(password),
        role="admin"
    )
    db.session.add(admin_user)
    db.session.commit()
    click.echo(f"Admin user created: {email}")


def init_app(app):
    """Register database commands with the Flask app."""
    app.cli.add_command(init_db_command)
    app.cli.add_command(create_admin_command)