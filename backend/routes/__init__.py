"""Routes package"""
from .auth_routes import auth_bp
from .predict_routes import predict_bp
from .alert_routes import alert_bp
from .log_routes import log_bp
from .traffic_routes import traffic_bp
from .traffic_mode_routes import traffic_mode_bp

__all__ = [
    'auth_bp',
    'predict_bp',
    'alert_bp',
    'log_bp',
    'traffic_bp',
    'traffic_mode_bp'
]
