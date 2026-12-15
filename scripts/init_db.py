#!/usr/bin/env python3
"""Safe database initialization script for NADA Association."""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models.user import User


def init_database():
    """Initialize the database with all tables."""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created successfully.")
        
        # Create default admin if not exists
        admin_email = os.getenv("ADMIN_EMAIL", "admin@nada.ma")
        admin_password = os.getenv("ADMIN_PASSWORD", "changeme123")
        
        existing_admin = User.query.filter_by(email=admin_email).first()
        if not existing_admin:
            from werkzeug.security import generate_password_hash
            admin = User(
                full_name="Administrateur",
                email=admin_email,
                password_hash=generate_password_hash(admin_password),
                role="admin"
            )
            db.session.add(admin)
            db.session.commit()
            print(f"Default admin created: {admin_email}")
        else:
            print(f"Admin already exists: {admin_email}")


if __name__ == "__main__":
    init_database()