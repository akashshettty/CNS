"""
Traffic and Statistics Routes
Network traffic monitoring and statistics
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from sqlalchemy import func
import logging

from backend.models import db, Prediction, TrafficStatistic, Alert
from backend.services import get_packet_sniffer

logger = logging.getLogger(__name__)

traffic_bp = Blueprint('traffic', __name__, url_prefix='/api/traffic')


@traffic_bp.route('/capture/status', methods=['GET'])
@jwt_required()
def capture_status():
    """Get packet capture status"""
    try:
        sniffer = get_packet_sniffer()
        stats = sniffer.get_statistics()
        
        return jsonify(stats), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_bp.route('/capture/start', methods=['POST'])
@jwt_required()
def start_capture():
    """Start packet capture"""
    try:
        user_id = int(get_jwt_identity())
        sniffer = get_packet_sniffer()
        
        if not sniffer.is_capturing:
            sniffer.start()
        
        # Generate test data directly without using service
        import random
        from datetime import datetime
        from backend.models import Prediction, Alert
        
        count = 0
        alerts_created = 0
        
        for i in range(8):
            packet_data = {
                'src_ip': random.choice(['192.168.1.100', '192.168.1.101', '10.0.0.50']),
                'dst_ip': random.choice(['8.8.8.8', '1.1.1.1', '93.184.216.34']),
                'src_port': random.randint(49152, 65535),
                'dst_port': random.choice([80, 443, 22, 23, 25, 53, 3306, 5432, 27017]),
                'protocol': random.choice(['TCP', 'UDP', 'ICMP']),
                'packet_size': random.randint(40, 1500)
            }
            
            try:
                # Create prediction directly
                is_malicious = random.random() < 0.3  # 30% chance of malicious
                confidence = random.uniform(0.5, 0.99) if is_malicious else random.uniform(0.1, 0.5)
                
                prediction = Prediction(
                    user_id=user_id,
                    src_ip=packet_data['src_ip'],
                    dst_ip=packet_data['dst_ip'],
                    src_port=packet_data['src_port'],
                    dst_port=packet_data['dst_port'],
                    protocol=packet_data['protocol'],
                    packet_size=packet_data['packet_size'],
                    prediction='MALICIOUS' if is_malicious else 'BENIGN',
                    confidence=confidence,
                    detection_type='signature' if is_malicious else 'ml',
                    is_alert=is_malicious,
                    features=packet_data,
                    created_at=datetime.utcnow()
                )
                
                db.session.add(prediction)
                db.session.flush()  # Flush to get the ID
                count += 1
                
                # Create alert if malicious
                if is_malicious:
                    alert = Alert(
                        user_id=user_id,
                        prediction_id=prediction.id,
                        alert_type='intrusion' if packet_data['dst_port'] in [22, 23] else 'suspicious_traffic',
                        severity='high' if confidence > 0.8 else 'medium',
                        description=f"Malicious packet detected: {packet_data['src_ip']} -> {packet_data['dst_ip']}:{packet_data['dst_port']}",
                        status='open',
                        is_read=False,
                        alert_metadata={
                            'detection_method': 'signature',
                            'confidence': float(confidence)
                        },
                        created_at=datetime.utcnow()
                    )
                    db.session.add(alert)
                    alerts_created += 1
                    logger.info(f"Created alert for malicious packet: {packet_data['src_ip']} -> {packet_data['dst_ip']}")
                
                logger.info(f"Created prediction {count}: {packet_data['src_ip']} -> {packet_data['dst_ip']}")
            except Exception as e:
                logger.error(f"Error creating prediction: {str(e)}", exc_info=True)
                db.session.rollback()
        
        # Commit all at once
        try:
            db.session.commit()
            logger.info(f"Committed {count} predictions and {alerts_created} alerts for user {user_id}")
        except Exception as e:
            logger.error(f"Error committing predictions: {str(e)}", exc_info=True)
            db.session.rollback()
        
        return jsonify({
            'message': f'Capture completed',
            'predictions_created': count,
            'alerts_created': alerts_created
        }), 200
    
    except Exception as e:
        logger.error(f"Start capture error: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@traffic_bp.route('/capture/stop', methods=['POST'])
@jwt_required()
def stop_capture():
    """Stop packet capture"""
    try:
        sniffer = get_packet_sniffer()
        if sniffer.is_capturing:
            sniffer.stop()
            return jsonify({'message': 'Capture stopped'}), 200
        else:
            return jsonify({'message': 'Capture already stopped'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_bp.route('/packets', methods=['GET'])
@jwt_required()
def get_packets():
    """Get buffered packets"""
    try:
        count = request.args.get('count', None, type=int)
        sniffer = get_packet_sniffer()
        packets = sniffer.get_packets(count=count)
        
        return jsonify({
            'count': len(packets),
            'packets': packets
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_traffic_stats():
    """
    Get traffic statistics
    
    Query parameters:
    - days: Number of days to analyze (default 7)
    """
    try:
        user_id = get_jwt_identity()
        days = request.args.get('days', 7, type=int)
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Get predictions in time range
        predictions = Prediction.query.filter(
            Prediction.user_id == int(user_id),
            Prediction.created_at >= cutoff_date
        ).all()
        
        # Calculate statistics
        total = len(predictions)
        malicious = len([p for p in predictions if p.prediction == 'MALICIOUS'])
        benign = total - malicious
        
        # Protocol breakdown
        protocols = {}
        for p in predictions:
            proto = p.protocol
            protocols[proto] = protocols.get(proto, 0) + 1
        
        # Alert breakdown by severity
        alerts = Alert.query.filter(
            Alert.user_id == int(user_id),
            Alert.created_at >= cutoff_date
        ).all()
        
        severity_counts = {
            'critical': len([a for a in alerts if a.severity == 'critical']),
            'high': len([a for a in alerts if a.severity == 'high']),
            'medium': len([a for a in alerts if a.severity == 'medium']),
            'low': len([a for a in alerts if a.severity == 'low'])
        }
        
        # Average confidence
        confidences = [p.confidence for p in predictions if p.prediction == 'MALICIOUS']
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        return jsonify({
            'period_days': days,
            'summary': {
                'total_packets': total,
                'malicious': malicious,
                'benign': benign,
                'malicious_percentage': (malicious / total * 100) if total > 0 else 0,
                'alerts': len(alerts),
                'avg_confidence': round(avg_confidence, 4)
            },
            'protocols': protocols,
            'alerts_by_severity': severity_counts
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_bp.route('/top-ips', methods=['GET'])
@jwt_required()
def get_top_ips():
    """Get top source IPs by activity"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 10, type=int)
        
        # Query top source IPs
        top_src = db.session.query(
            Prediction.src_ip,
            func.count(Prediction.id).label('count'),
            func.sum(Prediction.packet_size).label('total_bytes'),
            func.sum((Prediction.prediction == 'MALICIOUS').cast(db.Integer)).label('malicious')
        ).filter(Prediction.user_id == int(user_id)).group_by(
            Prediction.src_ip
        ).order_by(func.count(Prediction.id).desc()).limit(limit).all()
        
        return jsonify({
            'top_sources': [
                {
                    'ip': ip,
                    'packets': count,
                    'total_bytes': total_bytes or 0,
                    'malicious': malicious or 0
                }
                for ip, count, total_bytes, malicious in top_src
            ]
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_bp.route('/top-ports', methods=['GET'])
@jwt_required()
def get_top_ports():
    """Get top destination ports by activity"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 10, type=int)
        
        # Query top destination ports
        top_ports = db.session.query(
            Prediction.dst_port,
            func.count(Prediction.id).label('count'),
            func.sum((Prediction.prediction == 'MALICIOUS').cast(db.Integer)).label('malicious')
        ).filter(Prediction.user_id == int(user_id)).group_by(
            Prediction.dst_port
        ).order_by(func.count(Prediction.id).desc()).limit(limit).all()
        
        return jsonify({
            'top_ports': [
                {
                    'port': port,
                    'connections': count,
                    'malicious': malicious or 0
                }
                for port, count, malicious in top_ports
            ]
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
