"""
Hybrid IDS Detection Service
Combines signature-based and ML-based anomaly detection
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from collections import defaultdict, Counter
from enum import Enum

from backend.ml import get_ml_model, FeatureExtractor
from backend.utils import (
    DataValidator,
    PortScanner,
    ProtocolAnalyzer,
    AnomalyDetector
)

logger = logging.getLogger(__name__)


class DetectionType(Enum):
    """Detection result types"""
    BENIGN = 'BENIGN'
    MALICIOUS_ML = 'MALICIOUS'
    MALICIOUS_SIGNATURE = 'MALICIOUS'
    SUSPICIOUS = 'SUSPICIOUS'


class DetectionResult:
    """Container for detection results"""
    
    def __init__(self):
        self.is_malicious = False
        self.confidence = 0.0
        self.detection_type = 'unknown'
        self.reasons = []
        self.severity = 'low'
        self.metadata = {}
    
    def add_reason(self, reason: str):
        """Add detection reason"""
        self.reasons.append(reason)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'is_malicious': self.is_malicious,
            'confidence': self.confidence,
            'detection_type': self.detection_type,
            'reasons': self.reasons,
            'severity': self.severity,
            'metadata': self.metadata
        }


class HybridIDSEngine:
    """Hybrid Intrusion Detection System combining multiple detection methods"""
    
    def __init__(self, confidence_threshold: float = 0.6):
        """
        Initialize IDS engine
        
        Args:
            confidence_threshold: Confidence threshold for ML predictions
        """
        self.confidence_threshold = confidence_threshold
        self.ml_model = get_ml_model()
        
        # Track recent activity per IP
        self.ip_activity = defaultdict(list)
        self.port_scan_tracker = defaultdict(list)
        self.connection_tracker = defaultdict(lambda: {'count': 0, 'start_time': datetime.utcnow()})
        
        # Configuration
        self.port_scan_threshold = 50  # Unique ports in 60 seconds
        self.rapid_connection_threshold = 2000  # Connections in 60 seconds
        self.dos_packet_rate_threshold = 5000  # Packets per second
    
    def analyze_packet(self, packet_data: Dict) -> Tuple[bool, DetectionResult]:
        """
        Analyze single packet with hybrid detection
        
        Args:
            packet_data: Packet data dictionary
            
        Returns:
            Tuple of (is_malicious, DetectionResult)
        """
        # Validate packet data
        is_valid, error_msg = DataValidator.validate_packet_data(packet_data)
        if not is_valid:
            logger.warning(f"Invalid packet: {error_msg}")
            result = DetectionResult()
            result.is_malicious = False
            return False, result
        
        result = DetectionResult()
        
        # 1. Signature-based detection
        signature_result = self._signature_based_detection(packet_data)
        
        # 2. ML-based detection
        ml_result = self._ml_based_detection(packet_data)
        
        # 3. Anomaly detection
        anomaly_result = self._anomaly_detection(packet_data)
        
        # 4. Combine results
        self._combine_results(result, signature_result, ml_result, anomaly_result)
        
        # 5. Update tracking
        self._update_tracking(packet_data, result)
        
        return result.is_malicious, result
    
    def _signature_based_detection(self, packet_data: Dict) -> DetectionResult:
        """
        Signature-based detection using known attack patterns
        
        Args:
            packet_data: Packet data
            
        Returns:
            Detection result
        """
        result = DetectionResult()
        result.detection_type = 'signature'
        
        src_ip = packet_data['src_ip']
        dst_port = packet_data['dst_port']
        protocol = packet_data['protocol']
        
        # Check for port scanning
        self.port_scan_tracker[src_ip].append({
            'port': dst_port,
            'timestamp': datetime.utcnow()
        })
        
        # Clean old entries (> 60 seconds)
        cutoff_time = datetime.utcnow() - timedelta(seconds=60)
        self.port_scan_tracker[src_ip] = [
            entry for entry in self.port_scan_tracker[src_ip]
            if entry['timestamp'] > cutoff_time
        ]
        
        # Detect port scan
        ports_attempted = [entry['port'] for entry in self.port_scan_tracker[src_ip]]
        if PortScanner.detect_port_scan(src_ip, ports_attempted, threshold=self.port_scan_threshold):
            result.is_malicious = True
            result.add_reason(f"Port scan detected: {len(set(ports_attempted))} unique ports attempted")
            result.severity = 'high'
            result.confidence = 0.9
            return result
        
        # Check for suspicious protocol/port combinations
        if ProtocolAnalyzer.is_suspicious_protocol_combination(
            packet_data['src_ip'],
            packet_data['dst_ip'],
            protocol,
            dst_port
        ):
            result.add_reason(f"Suspicious {protocol} traffic on port {dst_port}")
            result.severity = 'medium'
            result.confidence = 0.7
        
        # Check for suspicious flags
        flags = packet_data.get('flags', '')
        if self._is_suspicious_tcp_flags(flags):
            result.add_reason(f"Suspicious TCP flags: {flags}")
            result.severity = 'high'
            result.confidence = max(result.confidence, 0.75)
        
        return result
    
    def _ml_based_detection(self, packet_data: Dict) -> DetectionResult:
        """
        ML-based anomaly detection
        
        Args:
            packet_data: Packet data
            
        Returns:
            Detection result
        """
        result = DetectionResult()
        result.detection_type = 'ml'
        
        try:
            # Extract features
            features = FeatureExtractor.extract_features(packet_data)
            
            # Get prediction
            label, confidence = self.ml_model.predict(features)
            
            if label == 'MALICIOUS' and confidence >= self.confidence_threshold:
                result.is_malicious = True
                result.add_reason(f"ML model detected malicious pattern (confidence: {confidence:.2f})")
                result.severity = 'high'
            
            result.confidence = confidence
        except Exception as e:
            logger.error(f"ML detection error: {str(e)}")
        
        return result
    
    def _anomaly_detection(self, packet_data: Dict) -> DetectionResult:
        """
        Detect unusual network behavior patterns
        
        Args:
            packet_data: Packet data
            
        Returns:
            Detection result
        """
        result = DetectionResult()
        result.detection_type = 'anomaly'
        
        src_ip = packet_data['src_ip']
        packet_size = packet_data['packet_size']
        
        # Track connection rate
        self.connection_tracker[src_ip]['count'] += 1
        conn_info = self.connection_tracker[src_ip]
        
        # Check connection age
        time_diff = (datetime.utcnow() - conn_info['start_time']).total_seconds()
        if time_diff > 60:
            conn_info['count'] = 1
            conn_info['start_time'] = datetime.utcnow()
            time_diff = 0.1  # Avoid division by zero
        
        # Detect DoS pattern (high packet rate)
        packet_rate = conn_info['count'] / max(time_diff, 0.1)
        if AnomalyDetector.is_high_packet_rate(packet_rate, threshold=self.dos_packet_rate_threshold):
            result.is_malicious = True
            result.add_reason(f"Possible DoS: high packet rate ({packet_rate:.1f} pps)")
            result.severity = 'critical'
            result.confidence = 0.85
        
        # Detect large packets
        if AnomalyDetector.is_large_packet_size(packet_size, threshold=1200):
            result.add_reason(f"Unusually large packet: {packet_size} bytes")
            result.severity = 'medium'
        
        # Detect rapid connections
        if AnomalyDetector.is_rapid_connections(conn_info['count'], threshold=self.rapid_connection_threshold):
            result.add_reason(f"Rapid connections: {conn_info['count']} in {time_diff:.0f}s")
            result.severity = 'high'
        
        return result
    
    def _combine_results(self, final_result: DetectionResult,
                        sig_result: DetectionResult,
                        ml_result: DetectionResult,
                        anom_result: DetectionResult):
        """
        Combine results from multiple detection methods
        
        Args:
            final_result: Final result object to populate
            sig_result: Signature detection result
            ml_result: ML detection result
            anom_result: Anomaly detection result
        """
        # Aggregate reasons
        for result in [sig_result, ml_result, anom_result]:
            final_result.reasons.extend(result.reasons)
        
        # Determine if malicious
        malicious_count = sum([
            sig_result.is_malicious,
            ml_result.is_malicious,
            anom_result.is_malicious
        ])
        
        final_result.is_malicious = malicious_count > 0
        
        # Calculate confidence as weighted average
        weights = {
            'signature': 1.0 if sig_result.is_malicious else 0.3,
            'ml': 1.0 if ml_result.is_malicious else 0.5,
            'anomaly': 1.0 if anom_result.is_malicious else 0.2
        }
        
        total_weight = sum(weights.values())
        final_result.confidence = (
            (sig_result.confidence * weights['signature'] +
             ml_result.confidence * weights['ml'] +
             anom_result.confidence * weights['anomaly']) / total_weight
        )
        
        # Determine severity
        severities = ['low', 'medium', 'high', 'critical']
        max_severity = max([sig_result.severity, ml_result.severity, anom_result.severity],
                          key=lambda x: severities.index(x) if x in severities else -1)
        final_result.severity = max_severity
        
        # Set detection type
        if sig_result.is_malicious and ml_result.is_malicious:
            final_result.detection_type = 'hybrid'
        elif ml_result.is_malicious:
            final_result.detection_type = 'ml'
        elif sig_result.is_malicious:
            final_result.detection_type = 'signature'
        else:
            final_result.detection_type = 'benign'
    
    def _is_suspicious_tcp_flags(self, flags: str) -> bool:
        """
        Check if TCP flags combination is suspicious
        
        Args:
            flags: TCP flags string
            
        Returns:
            True if suspicious
        """
        # Suspicious combinations
        suspicious_combos = [
            'FR',    # FIN + RST
            'FPA',   # FIN + PSH + ACK
            'SFR',   # SYN + FIN + RST
        ]
        
        return any(combo in flags for combo in suspicious_combos)
    
    def _update_tracking(self, packet_data: Dict, result: DetectionResult):
        """Update tracking data"""
        src_ip = packet_data['src_ip']
        self.ip_activity[src_ip].append({
            'timestamp': datetime.utcnow(),
            'is_malicious': result.is_malicious,
            'severity': result.severity
        })
        
        # Keep only recent activity
        cutoff_time = datetime.utcnow() - timedelta(minutes=5)
        self.ip_activity[src_ip] = [
            entry for entry in self.ip_activity[src_ip]
            if entry['timestamp'] > cutoff_time
        ]


# Global IDS instance
_ids_engine = None


def get_ids_engine(confidence_threshold: float = 0.6) -> HybridIDSEngine:
    """Get or create IDS engine instance"""
    global _ids_engine
    if _ids_engine is None:
        _ids_engine = HybridIDSEngine(confidence_threshold)
    return _ids_engine
