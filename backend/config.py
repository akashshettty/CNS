"""
Application Configuration
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
    
    # JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///ids_system.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Encryption
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY') or 'change-this-to-32-char-key!!!!!'
    
    # Packet Capture
    PACKET_CAPTURE_INTERFACE = os.environ.get('PACKET_INTERFACE') or None  # None = default interface
    PACKET_BUFFER_SIZE = 1000
    PACKET_TIMEOUT = 30
    
    # Model
    MODEL_PATH = os.environ.get('MODEL_PATH') or 'backend/ml/trained_model.pkl'
    FEATURE_COLUMNS_PATH = os.environ.get('FEATURE_COLUMNS') or 'backend/ml/feature_columns.json'
    
    # Alert Settings
    CONFIDENCE_THRESHOLD = 0.6
    ALERT_RETENTION_DAYS = 30
    LOG_RETENTION_DAYS = 90

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
