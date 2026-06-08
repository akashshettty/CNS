"""
Main Flask Application
AI-Based Network Intrusion Detection System
"""
import os
import logging
from datetime import datetime
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import json

from backend.config import config
from backend.models import db, User
from backend.database import init_db
from backend.routes import auth_bp, predict_bp, alert_bp, log_bp, traffic_bp, traffic_mode_bp
from backend.services import get_packet_sniffer, get_ids_engine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config_name=None):
    """
    Application factory
    
    Args:
        config_name: Configuration name ('development', 'production', 'testing')
        
    Returns:
        Flask application instance
    """
    # Get configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app_config = config.get(config_name, config['default'])
    
    # Create Flask app
    app = Flask(__name__)
    app.config.from_object(app_config)
    
    # Initialize extensions
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": ["*"]}})
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(alert_bp)
    app.register_blueprint(log_bp)
    app.register_blueprint(traffic_bp)
    app.register_blueprint(traffic_mode_bp)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """API health check"""
        sniffer = get_packet_sniffer()
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'packet_capture': {
                'is_capturing': sniffer.is_capturing,
                'packets_processed': sniffer.packet_count
            }
        }), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        logger.error(f"Internal error: {str(error)}")
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.errorhandler(401)
    def unauthorized(error):
        """Handle 401 errors"""
        return jsonify({'error': 'Unauthorized'}), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        """Handle 403 errors"""
        return jsonify({'error': 'Forbidden'}), 403
    
    # Context processors
    @app.before_request
    def before_request():
        """Before each request"""
        pass
    
    @app.after_request
    def after_request(response):
        """After each request"""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response
    
    # Database initialization
    with app.app_context():
        init_db(app)
        logger.info("✓ Database initialized")
    
    # Initialize services
    with app.app_context():
        sniffer = get_packet_sniffer()
        ids_engine = get_ids_engine()
        logger.info("✓ Services initialized")
        
        # Start packet capture (always start for demo purposes)
        logger.info("Starting packet capture...")
        sniffer.start()
        logger.info("✓ Packet capture started")
    
    return app


if __name__ == '__main__':
    # Create and run app
    app = create_app()
    
    # Run with development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config.get('DEBUG', False),
        use_reloader=False
    )
