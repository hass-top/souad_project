"""Flask extensions initialization."""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_cors import CORS

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()

# Login configuration
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
login_manager.session_protection = 'moderate'

# CORS configuration - will be initialized with the app
def init_cors(app):
    CORS(app, supports_credentials=True, origins=[]