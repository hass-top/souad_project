"""NADA Flask - User model."""
from app.extensions import db
from datetime import datetime


class User(db.Model):
    """User model for NADA association."""
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(40))
    city = db.Column(db.String(100))
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="user")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    lang = db.Column(db.String(2), nullable=False, default="ar")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    contact_messages = db.relationship(
        "ContactMessage", 
        backref="user", 
        lazy=True,
        cascade="all, delete-orphan"
    )
    volunteer_requests = db.relationship(
        "Volunteer", 
        backref="user", 
        lazy=True,
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<User {self.email}>"
    
    @property
    def is_authenticated(self):
        return self.is_active
    
    @property
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)
    
    def check_password(self, password):
        """Check if password is correct."""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)
    
    @staticmethod
    def load_user(user_id):
        """Load user by ID for Flask-Login."""
        from app.extensions import db
        return User.query.get(int(user_id))