"""User model for NADA Association Website."""
from extensions import db
from flask_login import UserMixin


class User(db.Model, UserMixin):
    """User model representing association members and admins."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(40), nullable=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='user', nullable=False)  # 'user' or 'admin'
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    lang = db.Column(db.String(5), default='ar', nullable=False)  # 'ar' or 'fr'
    last_login = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp(), nullable=False)
    
    def __repr__(self):
        return f"<User {self.email}>"
    
    def is_admin(self):
        return self.role == 'admin'