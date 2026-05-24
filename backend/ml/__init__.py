"""
Machine Learning Module
Handles model loading, feature extraction, and predictions
"""
import json
import pickle
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from typing import Dict, List, Tuple, Any
import logging

logger = logging.getLogger(__name__)


class MLModel:
    """Wrapper for ML model operations"""
    
    def __init__(self, model_path: str, features_path: str):
        """
        Initialize ML model
        
        Args:
            model_path: Path to pickled model file
            features_path: Path to feature columns JSON file
        """
        self.model_path = Path(model_path)
        self.features_path = Path(features_path)
        self.model = None
        self.feature_columns = []
        self.is_loaded = False
        self._load_model()
    
    def _load_model(self):
        """Load model and feature columns from disk"""
        try:
            # Load model
            if self.model_path.exists():
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info(f"✓ Loaded model from {self.model_path}")
            else:
                logger.warning(f"Model not found at {self.model_path}, using dummy model")
                self.model = self._create_dummy_model()
            
            # Load feature columns
            if self.features_path.exists():
                with open(self.features_path, 'r') as f:
                    feature_data = json.load(f)
                    self.feature_columns = feature_data.get('features', [])
                logger.info(f"✓ Loaded {len(self.feature_columns)} feature columns")
            else:
                logger.warning(f"Features not found at {self.features_path}")
                self.feature_columns = self._get_default_features()
            
            self.is_loaded = True
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            self.model = self._create_dummy_model()
            self.feature_columns = self._get_default_features()
            self.is_loaded = True
    
    def _create_dummy_model(self) -> RandomForestClassifier:
        """
        Create a dummy model for development/testing
        In production, a real trained model should be loaded
        
        Returns:
            Dummy RandomForest model
        """
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        
        # Create dummy training data
        X_dummy = np.random.randn(100, len(self._get_default_features()))
        y_dummy = np.random.choice([0, 1], 100)  # 0=BENIGN, 1=MALICIOUS
        
        model.fit(X_dummy, y_dummy)
        logger.info("Created dummy model for development")
        return model
    
    @staticmethod
    def _get_default_features() -> List[str]:
        """
        Get default feature list for model
        
        Returns:
            List of feature names
        """
        return [
            'packet_size', 'src_port', 'dst_port',
            'protocol_tcp', 'protocol_udp', 'protocol_icmp',
            'packet_rate', 'packet_entropy',
            'src_ip_hash', 'dst_ip_hash',
            'flags_syn', 'flags_fin', 'flags_rst',
            'duration', 'packets_sent', 'packets_received',
            'bytes_sent', 'bytes_received'
        ]
    
    def predict(self, features: np.ndarray) -> Tuple[str, float]:
        """
        Make prediction on packet features
        
        Args:
            features: Feature vector (numpy array)
            
        Returns:
            Tuple of (prediction_label, confidence_score)
        """
        if not self.is_loaded or self.model is None:
            return "BENIGN", 0.5
        
        try:
            # Ensure correct shape
            if features.ndim == 1:
                features = features.reshape(1, -1)
            
            # Predict
            prediction = self.model.predict(features)[0]
            probabilities = self.model.predict_proba(features)[0]
            
            # Get confidence and label
            confidence = max(probabilities)
            label = "MALICIOUS" if prediction == 1 else "BENIGN"
            
            return label, float(confidence)
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return "BENIGN", 0.5
    
    def predict_batch(self, features_batch: np.ndarray) -> List[Tuple[str, float]]:
        """
        Make predictions on batch of packets
        
        Args:
            features_batch: Batch of feature vectors
            
        Returns:
            List of (label, confidence) tuples
        """
        results = []
        for features in features_batch:
            label, conf = self.predict(features)
            results.append((label, conf))
        return results


class FeatureExtractor:
    """Extracts features from raw packet data"""
    
    @staticmethod
    def extract_features(packet_data: Dict) -> np.ndarray:
        """
        Extract ML features from packet data
        
        Args:
            packet_data: Raw packet data dictionary
            
        Returns:
            Feature vector as numpy array
        """
        features = []
        
        # Basic packet info
        features.append(float(packet_data.get('packet_size', 0)))
        features.append(float(packet_data.get('src_port', 0)))
        features.append(float(packet_data.get('dst_port', 0)))
        
        # Protocol encoding
        protocol = str(packet_data.get('protocol', 'TCP')).upper()
        features.append(1.0 if protocol == 'TCP' else 0.0)
        features.append(1.0 if protocol == 'UDP' else 0.0)
        features.append(1.0 if protocol == 'ICMP' else 0.0)
        
        # Packet rate
        features.append(float(packet_data.get('packet_rate', 0)))
        
        # Packet entropy (measure of randomness)
        packet_entropy = FeatureExtractor._calculate_entropy(
            packet_data.get('payload', b'')
        )
        features.append(packet_entropy)
        
        # IP hashing
        src_ip_hash = FeatureExtractor._hash_ip(packet_data.get('src_ip', '0.0.0.0'))
        dst_ip_hash = FeatureExtractor._hash_ip(packet_data.get('dst_ip', '0.0.0.0'))
        features.append(src_ip_hash)
        features.append(dst_ip_hash)
        
        # TCP flags
        flags = packet_data.get('flags', '')
        features.append(1.0 if 'S' in flags else 0.0)  # SYN
        features.append(1.0 if 'F' in flags else 0.0)  # FIN
        features.append(1.0 if 'R' in flags else 0.0)  # RST
        
        # Connection duration
        features.append(float(packet_data.get('duration', 0)))
        features.append(float(packet_data.get('packets_sent', 1)))
        features.append(float(packet_data.get('packets_received', 1)))
        features.append(float(packet_data.get('bytes_sent', 0)))
        features.append(float(packet_data.get('bytes_received', 0)))
        
        return np.array(features)
    
    @staticmethod
    def _calculate_entropy(data: bytes) -> float:
        """
        Calculate Shannon entropy of data
        
        Args:
            data: Byte data
            
        Returns:
            Entropy value (0.0-8.0)
        """
        if len(data) == 0:
            return 0.0
        
        # Calculate frequency of each byte
        frequencies = {}
        for byte in data:
            frequencies[byte] = frequencies.get(byte, 0) + 1
        
        # Calculate entropy
        entropy = 0.0
        data_len = len(data)
        for count in frequencies.values():
            probability = count / data_len
            entropy -= probability * (np.log2(probability) if probability > 0 else 0)
        
        return entropy
    
    @staticmethod
    def _hash_ip(ip: str) -> float:
        """
        Convert IP to normalized float (0.0-1.0)
        
        Args:
            ip: IP address string
            
        Returns:
            Normalized float value
        """
        try:
            parts = [int(p) for p in ip.split('.')]
            value = sum(p * (256 ** (3 - i)) for i, p in enumerate(parts))
            return (value % 1000) / 1000.0
        except:
            return 0.0
    
    @staticmethod
    def extract_features_batch(packets_data: List[Dict]) -> np.ndarray:
        """
        Extract features from batch of packets
        
        Args:
            packets_data: List of packet data dictionaries
            
        Returns:
            Feature matrix (n_samples, n_features)
        """
        features_list = []
        for packet in packets_data:
            features = FeatureExtractor.extract_features(packet)
            features_list.append(features)
        
        return np.array(features_list)


# Global model instance
_ml_model = None


def get_ml_model(model_path: str = None, features_path: str = None) -> MLModel:
    """
    Get or create ML model instance
    
    Args:
        model_path: Path to model file
        features_path: Path to features file
        
    Returns:
        MLModel instance
    """
    global _ml_model
    if _ml_model is None:
        _ml_model = MLModel(
            model_path or 'backend/ml/model.pkl',
            features_path or 'backend/ml/feature_columns.json'
        )
    return _ml_model
