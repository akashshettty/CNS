"""
Database Models
SQLAlchemy models for users, predictions, alerts, and logs
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.dialects.sqlite import JSON

db = SQLAlchemy()


class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin', 'user', 'analyst'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    predictions = db.relationship('Prediction', backref='user', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('Alert', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password: str):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class Prediction(db.Model):
    """Model for storing ML predictions"""
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Network info
    src_ip = db.Column(db.String(45), nullable=False, index=True)  # IPv6 compatible
    dst_ip = db.Column(db.String(45), nullable=False, index=True)
    src_port = db.Column(db.Integer, nullable=False)
    dst_port = db.Column(db.Integer, nullable=False)
    protocol = db.Column(db.String(10), nullable=False)
    packet_size = db.Column(db.Integer, nullable=False)
    
    # Prediction results
    prediction = db.Column(db.String(20), nullable=False)  # 'BENIGN' or 'MALICIOUS'
    confidence = db.Column(db.Float, nullable=False)
    
    # Feature data (JSON)
    features = db.Column(JSON)
    
    # Detection info
    detection_type = db.Column(db.String(50))  # 'ml', 'signature', 'hybrid'
    is_alert = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    alert = db.relationship('Alert', backref='prediction', uselist=False, cascade='all, delete-orphan')
    logs = db.relationship('EncryptedLog', backref='prediction', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'src_ip': self.src_ip,
            'dst_ip': self.dst_ip,
            'src_port': self.src_port,
            'dst_port': self.dst_port,
            'protocol': self.protocol,
            'packet_size': self.packet_size,
            'prediction': self.prediction,
            'confidence': round(self.confidence, 4),
            'detection_type': self.detection_type,
            'is_alert': self.is_alert,
            'created_at': self.created_at.isoformat()
        }


class Alert(db.Model):
    """Model for security alerts"""
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'), nullable=False)
    
    # Alert info
    alert_type = db.Column(db.String(50), nullable=False)  # 'intrusion', 'port_scan', 'dos', etc.
    severity = db.Column(db.String(20), nullable=False)  # 'low', 'medium', 'high', 'critical'
    description = db.Column(db.Text)
    
    # Status
    status = db.Column(db.String(20), default='open')  # 'open', 'acknowledged', 'resolved'
    is_read = db.Column(db.Boolean, default=False)
    
    # Metadata
    alert_metadata = db.Column(JSON)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'description': self.description,
            'status': self.status,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat(),
            'prediction': self.prediction.to_dict()
        }


class EncryptedLog(db.Model):
    """Model for encrypted audit logs"""
    __tablename__ = 'encrypted_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'), nullable=False)
    
    # Encrypted fields
    encrypted_ip_info = db.Column(db.Text, nullable=False)  # Contains src_ip, dst_ip
    encrypted_attack_type = db.Column(db.Text, nullable=False)
    encrypted_details = db.Column(db.Text, nullable=False)  # Full encrypted log details
    
    # Unencrypted metadata for indexing
    log_level = db.Column(db.String(20), default='INFO')  # 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    is_decrypted_cache = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self, decrypted_data=None):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'log_level': self.log_level,
            'created_at': self.created_at.isoformat(),
            'data': decrypted_data  # Will be populated by service
        }


class TrafficStatistic(db.Model):
    """Model for aggregated traffic statistics"""
    __tablename__ = 'traffic_statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Timestamp (hourly aggregation)
    hour = db.Column(db.DateTime, nullable=False, index=True)
    
    # Statistics
    total_packets = db.Column(db.Integer, default=0)
    total_bytes = db.Column(db.Integer, default=0)
    benign_count = db.Column(db.Integer, default=0)
    malicious_count = db.Column(db.Integer, default=0)
    alert_count = db.Column(db.Integer, default=0)
    
    # Protocol breakdown
    tcp_count = db.Column(db.Integer, default=0)
    udp_count = db.Column(db.Integer, default=0)
    icmp_count = db.Column(db.Integer, default=0)
    
    # Unique sources/destinations
    unique_src_ips = db.Column(db.Integer, default=0)
    unique_dst_ips = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'hour': self.hour.isoformat(),
            'total_packets': self.total_packets,
            'total_bytes': self.total_bytes,
            'benign': self.benign_count,
            'malicious': self.malicious_count,
            'alerts': self.alert_count,
            'protocols': {
                'tcp': self.tcp_count,
                'udp': self.udp_count,
                'icmp': self.icmp_count
            },
            'unique_sources': self.unique_src_ips,
            'unique_destinations': self.unique_dst_ips
        }


class SystemConfig(db.Model):
    """Model for system configuration"""
    __tablename__ = 'system_config'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=False)
    description = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @classmethod
    def get_config(cls, key: str, default=None):
        """Get config value by key"""
        config = cls.query.filter_by(key=key).first()
        if config:
            try:
                return json.loads(config.value)
            except:
                return config.value
        return default
    
    @classmethod
    def set_config(cls, key: str, value, description: str = None):
        """Set config value"""
        config = cls.query.filter_by(key=key).first()
        if not config:
            config = cls(key=key)
        
        if isinstance(value, dict):
            config.value = json.dumps(value)
        else:
            config.value = str(value)
        
        if description:
            config.description = description
        
        db.session.add(config)
        db.session.commit()
        return config


class TrafficMode(db.Model):
    """Model for tracking traffic mode settings"""
    __tablename__ = 'traffic_mode'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    # Mode settings
    current_mode = db.Column(db.String(50), default='dataset_simulation')  # 'dataset_simulation' or 'real_time_capture'
    is_active = db.Column(db.Boolean, default=False)
    
    # Dataset mode settings
    generation_rate = db.Column(db.Integer, default=10)  # packets per second
    dataset_path = db.Column(db.String(255))
    
    # Real-time mode settings
    network_interface = db.Column(db.String(50))  # Network interface (eth0, wlan0, etc)
    packet_buffer_size = db.Column(db.Integer, default=1000)
    
    # Statistics
    total_packets = db.Column(db.Integer, default=0)
    packets_this_session = db.Column(db.Integer, default=0)
    mode_started_at = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref='traffic_mode', uselist=False)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'current_mode': self.current_mode,
            'is_active': self.is_active,
            'generation_rate': self.generation_rate,
            'network_interface': self.network_interface,
            'total_packets': self.total_packets,
            'packets_this_session': self.packets_this_session,
            'mode_started_at': self.mode_started_at.isoformat() if self.mode_started_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


import json
