"""
Database Initialization and Management
"""
import json
from flask import Flask
from backend.models import db, User, SystemConfig


def init_db(app: Flask):
    """
    Initialize database with Flask app
    
    Args:
        app: Flask application instance
    """
    # Only initialize if not already done
    if 'sqlalchemy' not in app.extensions:
        db.init_app(app)
    
    with app.app_context():
        db.create_all()
        _initialize_default_data()


def _initialize_default_data():
    """Initialize default data (admin user, configs)"""
    
    # Create default admin user if not exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@cns-ids.local',
            role='admin',
            is_active=True
        )
        admin.set_password('admin@123')  # Change in production!
        db.session.add(admin)
        print("✓ Created default admin user (username: admin, password: admin@123)")
    
    # Create default user
    user = User.query.filter_by(username='analyst').first()
    if not user:
        user = User(
            username='analyst',
            email='analyst@cns-ids.local',
            role='analyst',
            is_active=True
        )
        user.set_password('analyst@123')  # Change in production!
        db.session.add(user)
        print("✓ Created default analyst user (username: analyst, password: analyst@123)")
    
    # Initialize system configs
    configs = {
        'CONFIDENCE_THRESHOLD': {
            'value': 0.6,
            'description': 'ML model confidence threshold for alerts'
        },
        'PACKET_CAPTURE_ENABLED': {
            'value': True,
            'description': 'Enable real-time packet capture'
        },
        'ALERT_RETENTION_DAYS': {
            'value': 30,
            'description': 'Days to retain alerts'
        },
        'LOG_RETENTION_DAYS': {
            'value': 90,
            'description': 'Days to retain encrypted logs'
        },
        'MAX_PACKETS_BUFFER': {
            'value': 1000,
            'description': 'Maximum packets to buffer before processing'
        }
    }
    
    for key, config_data in configs.items():
        existing = SystemConfig.query.filter_by(key=key).first()
        if not existing:
            config = SystemConfig(
                key=key,
                value=json.dumps(config_data['value']),
                description=config_data['description']
            )
            db.session.add(config)
    
    db.session.commit()
    print("✓ Initialized default system configurations")


def create_user(username: str, email: str, password: str, role: str = 'user'):
    """
    Create a new user
    
    Args:
        username: Username
        email: Email address
        password: Password
        role: User role (admin, analyst, user)
    """
    existing = User.query.filter_by(username=username).first()
    if existing:
        raise ValueError(f"User {username} already exists")
    
    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def reset_database(app: Flask):
    """
    Reset database (DANGEROUS - only for development)
    
    Args:
        app: Flask application instance
    """
    with app.app_context():
        print("⚠ Dropping all tables...")
        db.drop_all()
        print("✓ Creating new tables...")
        db.create_all()
        print("✓ Initializing default data...")
        _initialize_default_data()
        print("✓ Database reset complete")
