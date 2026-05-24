"""
Log Routes
Encrypted audit log management
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

from backend.services import get_log_service
from backend.models import db, User

logger = logging.getLogger(__name__)

log_bp = Blueprint('logs', __name__, url_prefix='/api/logs')


def require_admin(f):
    """Decorator to check if user is admin"""
    @jwt_required()
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function


@log_bp.route('/', methods=['GET'])
@require_admin
def get_logs():
    """
    Get encrypted logs (admin only)
    
    Query parameters:
    - limit: Number of logs (default 100)
    - skip: Number to skip (default 0)
    - decrypt: Whether to decrypt (default false)
    """
    try:
        limit = request.args.get('limit', 100, type=int)
        skip = request.args.get('skip', 0, type=int)
        decrypt = request.args.get('decrypt', 'false').lower() == 'true'
        
        log_service = get_log_service()
        logs = log_service.get_logs(limit=limit, skip=skip, decrypt=decrypt)
        
        return jsonify({
            'count': len(logs),
            'logs': logs
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@log_bp.route('/<int:log_id>', methods=['GET'])
@require_admin
def get_log(log_id):
    """Get specific log with decryption"""
    try:
        log_service = get_log_service()
        log = log_service.get_log(log_id, decrypt=True)
        
        if not log:
            return jsonify({'error': 'Log not found'}), 404
        
        return jsonify(log), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@log_bp.route('/prediction/<int:prediction_id>', methods=['GET'])
@require_admin
def get_prediction_logs(prediction_id):
    """Get all logs for a prediction"""
    try:
        decrypt = request.args.get('decrypt', 'true').lower() == 'true'
        
        log_service = get_log_service()
        logs = log_service.get_logs_for_prediction(prediction_id, decrypt=decrypt)
        
        return jsonify({
            'count': len(logs),
            'logs': logs
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@log_bp.route('/summary', methods=['GET'])
@require_admin
def log_summary():
    """Get log summary"""
    try:
        days = request.args.get('days', 7, type=int)
        
        log_service = get_log_service()
        summary = log_service.get_attack_summary(days=days)
        
        return jsonify(summary), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@log_bp.route('/cleanup', methods=['POST'])
@require_admin
def cleanup_logs():
    """Delete old logs (admin only)"""
    try:
        retention_days = request.json.get('retention_days', 90)
        
        log_service = get_log_service()
        deleted = log_service.cleanup_old_logs(retention_days=retention_days)
        
        return jsonify({
            'message': 'Cleanup completed',
            'deleted_count': deleted
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
