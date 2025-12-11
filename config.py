import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///anniversary_app.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    # Auto-detect HTTPS from environment or request
    USE_HTTPS = os.environ.get('USE_HTTPS', 'False').lower() == 'true'
    SESSION_COOKIE_SECURE = USE_HTTPS  # Automatically set based on HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Employee CSV configuration
    EMPLOYEES_CSV_PATH = os.environ.get('EMPLOYEES_CSV_PATH') or 'data/employees.csv'
    
    # Encryption configuration
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY') or 'dev-encryption-key-32-bytes-long!'[:32]
    
    # Admin PIN (change in production)
    ADMIN_PIN = os.environ.get('ADMIN_PIN') or '0000'
    ADMIN_CWS_ID = os.environ.get('ADMIN_CWS_ID') or 'ADMIN'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
