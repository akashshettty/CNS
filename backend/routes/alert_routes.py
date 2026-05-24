"""
Alert Routes
Management of security alerts
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

from backend.services import get_prediction_service
from backend.models import db, Alert

logger = logging.getLogger(__name__)

alert_bp = Blueprint('alert', __name__, url_prefix='/api/alerts')


@alert_bp.route('/', methods=['GET'])
@jwt_required()
def get_alerts():
    """
    Get alerts for user
    
    Query parameters:
    - limit: Number of alerts (default 100)
    - skip: Number to skip (default 0)
    - status: Filter by status (open, acknowledged, resolved)
    """
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 100, type=int)
        skip = request.args.get('skip', 0, type=int)
        status = request.args.get('status')
        
        pred_service = get_prediction_service(int(user_id))
        alerts = pred_service.get_alerts(limit=limit, skip=skip, status=status)
        
        return jsonify({
            'count': len(alerts),
            'alerts': alerts
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alert_bp.route('/<int:alert_id>', methods=['GET'])
@jwt_required()
def get_alert(alert_id):
    """Get specific alert"""
    try:
        user_id = get_jwt_identity()
        alert = Alert.query.filter_by(id=alert_id, user_id=int(user_id)).first()
        
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        return jsonify(alert.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alert_bp.route('/<int:alert_id>/acknowledge', methods=['POST'])
@jwt_required()
def acknowledge_alert(alert_id):
    """Acknowledge alert"""
    try:
        user_id = get_jwt_identity()
        alert = Alert.query.filter_by(id=alert_id, user_id=int(user_id)).first()
        
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        pred_service = get_prediction_service(int(user_id))
        if pred_service.acknowledge_alert(alert_id):
            return jsonify({'message': 'Alert acknowledged'}), 200
        else:
            return jsonify({'error': 'Failed to acknowledge alert'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alert_bp.route('/<int:alert_id>/resolve', methods=['POST'])
@jwt_required()
def resolve_alert(alert_id):
    """Resolve alert"""
    try:
        user_id = get_jwt_identity()
        alert = Alert.query.filter_by(id=alert_id, user_id=int(user_id)).first()
        
        if not alert:
            return jsonify({'error': 'Alert not found'}), 404
        
        pred_service = get_prediction_service(int(user_id))
        if pred_service.resolve_alert(alert_id):
            return jsonify({'message': 'Alert resolved'}), 200
        else:
            return jsonify({'error': 'Failed to resolve alert'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@alert_bp.route('/summary', methods=['GET'])
@jwt_required()
def alert_summary():
    """Get alert summary"""
    try:
        user_id = get_jwt_identity()
        
        open_alerts = Alert.query.filter_by(user_id=int(user_id), status='open').count()
        acknowledged = Alert.query.filter_by(user_id=int(user_id), status='acknowledged').count()
        resolved = Alert.query.filter_by(user_id=int(user_id), status='resolved').count()
        
        # Severity breakdown
        critical = Alert.query.filter_by(user_id=int(user_id), severity='critical').count()
        high = Alert.query.filter_by(user_id=int(user_id), severity='high').count()
        medium = Alert.query.filter_by(user_id=int(user_id), severity='medium').count()
        low = Alert.query.filter_by(user_id=int(user_id), severity='low').count()
        
        return jsonify({
            'status': {
                'open': open_alerts,
                'acknowledged': acknowledged,
                'resolved': resolved
            },
            'severity': {
                'critical': critical,
                'high': high,
                'medium': medium,
                'low': low
            }
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
