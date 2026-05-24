"""
Prediction and Detection Routes
Packet analysis and intrusion detection endpoints
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

from backend.services import get_prediction_service, get_log_service
from backend.models import db, Prediction
from backend.utils import DataValidator

logger = logging.getLogger(__name__)

predict_bp = Blueprint('predict', __name__, url_prefix='/api/predict')


@predict_bp.route('/analyze', methods=['POST'])
@jwt_required()
def analyze_packet():
    """
    Analyze packet and get prediction
    
    Request body:
    {
        "src_ip": "192.168.1.100",
        "dst_ip": "8.8.8.8",
        "src_port": 54321,
        "dst_port": 443,
        "protocol": "TCP",
        "packet_size": 512,
        "flags": "S",
        "payload": "..."
    }
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate packet data
        is_valid, error_msg = DataValidator.validate_packet_data(data)
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        
        # Get prediction
        pred_service = get_prediction_service(int(user_id))
        result = pred_service.predict_packet(data, int(user_id))
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@predict_bp.route('/batch', methods=['POST'])
@jwt_required()
def analyze_batch():
    """
    Analyze batch of packets
    
    Request body:
    {
        "packets": [
            {packet_data1},
            {packet_data2},
            ...
        ]
    }
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'packets' not in data or not isinstance(data['packets'], list):
            return jsonify({'error': 'Invalid batch format'}), 400
        
        packets = data['packets'][:100]  # Limit to 100 packets
        
        pred_service = get_prediction_service(int(user_id))
        results = []
        
        for packet_data in packets:
            is_valid, error_msg = DataValidator.validate_packet_data(packet_data)
            if not is_valid:
                results.append({'error': error_msg})
                continue
            
            try:
                result = pred_service.predict_packet(packet_data, user_id)
                results.append(result)
            except Exception as e:
                results.append({'error': str(e)})
        
        return jsonify({
            'total': len(packets),
            'processed': len([r for r in results if 'error' not in r]),
            'results': results
        }), 200
    
    except Exception as e:
        logger.error(f"Batch analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@predict_bp.route('/predictions', methods=['GET'])
@jwt_required()
def get_predictions():
    """Get user's predictions"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 100, type=int)
        skip = request.args.get('skip', 0, type=int)
        
        pred_service = get_prediction_service(int(user_id))
        predictions = pred_service.get_predictions(limit=limit, skip=skip)
        
        return jsonify({
            'count': len(predictions),
            'predictions': predictions
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@predict_bp.route('/prediction/<int:prediction_id>', methods=['GET'])
@jwt_required()
def get_prediction(prediction_id):
    """Get specific prediction"""
    try:
        user_id = get_jwt_identity()
        prediction = Prediction.query.filter_by(id=prediction_id, user_id=int(user_id)).first()
        
        if not prediction:
            return jsonify({'error': 'Prediction not found'}), 404
        
        return jsonify(prediction.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@predict_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """Get prediction statistics"""
    try:
        user_id = get_jwt_identity()
        pred_service = get_prediction_service(int(user_id))
        stats = pred_service.get_prediction_stats()
        
        return jsonify(stats), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
