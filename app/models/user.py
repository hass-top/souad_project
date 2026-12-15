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
    email_verified = db.Column(db.Boolean, nullable=False, default=False)
    confirmation_token = db.Column(db.String(100))
    confirmed_at = db.Column(db.DateTime)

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

    def verify_token(self, token):
        """Verify the confirmation token."""
        s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        try:
            email = s.loads(token, salt="email-confirmation")
            user = User.query.filter_by(email=email).first()
            if user and not user.email_verified:
                user.email_verified = True
                user.confirmed_at = datetime.utcnow()
                user.confirmation_token = None
                db.session.add(user)
                db.session.commit()
            return user
        except Exception:
            return None

    @staticmethod
    def load_user(user_id):
        """Load user by ID for Flask-Login."""
        return User.query.get(int(user_id))
