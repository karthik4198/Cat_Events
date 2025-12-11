from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_name='development'):
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Auto-detect HTTPS from request headers (for reverse proxy setups)
    @app.before_request
    def detect_https():
        """Detect if request is over HTTPS and update session cookie security"""
        from flask import request
        if request.is_secure or request.headers.get('X-Forwarded-Proto') == 'https':
            app.config['SESSION_COOKIE_SECURE'] = True
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Register blueprints
    from app.routes import auth, main, voting, activities, admin, qr_verify
    
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(voting.bp)
    app.register_blueprint(activities.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(qr_verify.bp)
    
    return app
