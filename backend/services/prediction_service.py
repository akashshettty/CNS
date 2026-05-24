"""
Prediction Service
Handles packet analysis and prediction storage
"""
import logging
from datetime import datetime
from typing import Dict, Optional, List
from sqlalchemy import desc

from backend.models import db, Prediction, Alert, User
from backend.services.ids_engine import get_ids_engine
from backend.utils import get_encryption_manager

logger = logging.getLogger(__name__)


class PredictionService:
    """Service for managing predictions and alerts"""
    
    def __init__(self, user_id: int = None):
        """
        Initialize prediction service
        
        Args:
            user_id: User ID for filtering predictions
        """
        self.user_id = user_id
        self.ids_engine = get_ids_engine()
        self.encryption = get_encryption_manager()
    
    def predict_packet(self, packet_data: Dict, user_id: int = None) -> Dict:
        """
        Analyze packet and create prediction record
        
        Args:
            packet_data: Packet data dictionary
            user_id: User ID (defaults to self.user_id)
            
        Returns:
            Prediction result dictionary
        """
        user_id = user_id or self.user_id
        
        # Perform hybrid IDS analysis
        is_malicious, detection_result = self.ids_engine.analyze_packet(packet_data)
        
        # Create prediction record
        prediction = Prediction(
            user_id=user_id,
            src_ip=packet_data.get('src_ip', '0.0.0.0'),
            dst_ip=packet_data.get('dst_ip', '0.0.0.0'),
            src_port=packet_data.get('src_port', 0),
            dst_port=packet_data.get('dst_port', 0),
            protocol=packet_data.get('protocol', 'TCP'),
            packet_size=packet_data.get('packet_size', 0),
            prediction='MALICIOUS' if is_malicious else 'BENIGN',
            confidence=detection_result.confidence,
            features=packet_data,
            detection_type=detection_result.detection_type,
            is_alert=is_malicious
        )
        
        db.session.add(prediction)
        db.session.commit()
        
        # Create alert if malicious
        if is_malicious:
            alert = self._create_alert(prediction, detection_result, user_id)
        
        logger.info(f"Prediction saved: {prediction.prediction} "
                   f"({detection_result.confidence:.2f}) - {detection_result.detection_type}")
        
        return {
            'prediction_id': prediction.id,
            'result': detection_result.to_dict(),
            'packet_info': {
                'src_ip': prediction.src_ip,
                'dst_ip': prediction.dst_ip,
                'src_port': prediction.src_port,
                'dst_port': prediction.dst_port,
                'protocol': prediction.protocol,
                'packet_size': prediction.packet_size
            }
        }
    
    def _create_alert(self, prediction: Prediction, detection_result,
                     user_id: int) -> Alert:
        """
        Create alert for malicious prediction
        
        Args:
            prediction: Prediction record
            detection_result: Detection result object
            user_id: User ID
            
        Returns:
            Alert record
        """
        # Determine alert type
        alert_type = 'intrusion'
        if 'port scan' in ' '.join(detection_result.reasons).lower():
            alert_type = 'port_scan'
        elif 'dos' in ' '.join(detection_result.reasons).lower():
            alert_type = 'dos'
        
        alert = Alert(
            user_id=user_id,
            prediction_id=prediction.id,
            alert_type=alert_type,
            severity=detection_result.severity,
            description='; '.join(detection_result.reasons),
            status='open',
            metadata={
                'detection_type': detection_result.detection_type,
                'confidence': detection_result.confidence,
                'ml_confidence': detection_result.metadata.get('ml_confidence'),
                'signature_matched': 'signature' in detection_result.detection_type
            }
        )
        
        db.session.add(alert)
        db.session.commit()
        
        logger.warning(f"ALERT CREATED: {alert_type.upper()} - {alert.severity.upper()} "
                      f"(Prediction: {prediction.id})")
        
        return alert
    
    def get_predictions(self, limit: int = 100, skip: int = 0,
                       user_id: int = None) -> List[Dict]:
        """
        Get recent predictions
        
        Args:
            limit: Number of predictions to return
            skip: Number of predictions to skip
            user_id: Filter by user ID
            
        Returns:
            List of prediction dictionaries
        """
        user_id = user_id or self.user_id
        
        query = Prediction.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        predictions = query.order_by(desc(Prediction.created_at)).limit(limit).offset(skip).all()
        
        return [p.to_dict() for p in predictions]
    
    def get_alerts(self, limit: int = 100, skip: int = 0,
                  user_id: int = None, status: str = None) -> List[Dict]:
        """
        Get alerts
        
        Args:
            limit: Number of alerts to return
            skip: Number to skip
            user_id: Filter by user
            status: Filter by status (open, acknowledged, resolved)
            
        Returns:
            List of alert dictionaries
        """
        user_id = user_id or self.user_id
        
        query = Alert.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(status=status)
        
        alerts = query.order_by(desc(Alert.created_at)).limit(limit).offset(skip).all()
        
        return [a.to_dict() for a in alerts]
    
    def acknowledge_alert(self, alert_id: int) -> bool:
        """
        Mark alert as acknowledged
        
        Args:
            alert_id: Alert ID
            
        Returns:
            True if successful
        """
        alert = Alert.query.get(alert_id)
        if not alert:
            return False
        
        alert.status = 'acknowledged'
        alert.is_read = True
        alert.acknowledged_at = datetime.utcnow()
        db.session.commit()
        
        return True
    
    def resolve_alert(self, alert_id: int) -> bool:
        """
        Mark alert as resolved
        
        Args:
            alert_id: Alert ID
            
        Returns:
            True if successful
        """
        alert = Alert.query.get(alert_id)
        if not alert:
            return False
        
        alert.status = 'resolved'
        db.session.commit()
        
        return True
    
    def get_prediction_stats(self, user_id: int = None) -> Dict:
        """
        Get prediction statistics
        
        Args:
            user_id: Filter by user
            
        Returns:
            Statistics dictionary
        """
        user_id = user_id or self.user_id
        
        query = Prediction.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        total = query.count()
        malicious = query.filter_by(prediction='MALICIOUS').count()
        benign = query.filter_by(prediction='BENIGN').count()
        
        # Get alerts
        alert_query = Alert.query
        if user_id:
            alert_query = alert_query.filter_by(user_id=user_id)
        
        open_alerts = alert_query.filter_by(status='open').count()
        
        return {
            'total_predictions': total,
            'malicious': malicious,
            'benign': benign,
            'malicious_percentage': (malicious / total * 100) if total > 0 else 0,
            'open_alerts': open_alerts
        }


# Global service instance
_prediction_service = None


def get_prediction_service(user_id: int = None) -> PredictionService:
    """Get or create prediction service instance"""
    return PredictionService(user_id)
