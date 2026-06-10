"""
Machine Learning Module
Handles model loading, feature extraction, and predictions
"""
import json
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from typing import Dict, List, Tuple, Any
import logging
import joblib

logger = logging.getLogger(__name__)


class MLModel:
    """Wrapper for ML model operations"""
    
    def __init__(self, model_path: str, features_path: str):
        """
        Initialize ML model
        
        Args:
            model_path: Path to model file
            features_path: Path to feature columns JSON file
        """
        self.model_path = Path(model_path)
        self.features_path = Path(features_path)
        self.model = None
        self.feature_columns = []
        self.scaler = None
        self.encoders = None
        self.label_encoder = None
        self.is_loaded = False
        self._load_model()
    
    def _load_model(self):
        """Load model and feature columns from disk"""
        try:
            # Load model paths
            scaler_path = self.model_path.parent / 'scaler.pkl'
            encoders_path = self.model_path.parent / 'encoders.pkl'
            label_encoder_path = self.model_path.parent / 'label_encoder.pkl'
            
            # Load model using joblib
            if self.model_path.exists():
                self.model = joblib.load(self.model_path)
                logger.info(f"✓ Loaded model from {self.model_path}")
            else:
                logger.warning(f"Model not found at {self.model_path}, using dummy model")
                self.model = self._create_dummy_model()
            
            # Load feature columns
            if self.features_path.exists():
                with open(self.features_path, 'r') as f:
                    feature_data = json.load(f)
                    if isinstance(feature_data, list):
                        self.feature_columns = feature_data
                    else:
                        self.feature_columns = feature_data.get('features', [])
                logger.info(f"✓ Loaded {len(self.feature_columns)} feature columns")
            else:
                logger.warning(f"Features not found at {self.features_path}")
                self.feature_columns = self._get_default_features()
            
            # Load scaler, encoders, label_encoder
            self.scaler = joblib.load(scaler_path) if scaler_path.exists() else None
            self.encoders = joblib.load(encoders_path) if encoders_path.exists() else None
            self.label_encoder = joblib.load(label_encoder_path) if label_encoder_path.exists() else None
            
            if self.scaler:
                logger.info(f"✓ Loaded scaler from {scaler_path}")
            if self.encoders:
                logger.info(f"✓ Loaded encoders from {encoders_path}")
            if self.label_encoder:
                logger.info(f"✓ Loaded label encoder from {label_encoder_path}")
            
            self.is_loaded = True
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}", exc_info=True)
            self.model = self._create_dummy_model()
            self.feature_columns = self._get_default_features()
            self.scaler = None
            self.encoders = None
            self.label_encoder = None
            self.is_loaded = True
    
    def _create_dummy_model(self) -> RandomForestClassifier:
        """
        Create a dummy model for development/testing
        In production, a real trained model should be loaded
        
        Returns:
            Dummy RandomForest model
        """
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        
        # Determine number of features for the dummy model
        num_features = len(self.feature_columns) if self.feature_columns else len(self._get_default_features())
        
        # Create dummy training data
        X_dummy = np.random.randn(100, num_features)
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
    
    def _align_and_preprocess(self, packet_data: Dict[str, Any]) -> np.ndarray:
        """
        Extracts, encodes, aligns, and scales features from raw packet data
        for the 41-feature NSL-KDD model.
        """
        # 1. Determine if this is already a full dataset packet or needs extraction
        # A dataset packet contains keys like 'protocol_type', 'service', 'flag'
        if 'protocol_type' in packet_data or 'service' in packet_data:
            raw_features = packet_data.copy()
        else:
            # We map Scapy/unified packet features to NSL-KDD features
            protocol = str(packet_data.get('protocol', 'TCP')).lower()
            
            # Map TCP flags to flag strings expected by NSL-KDD (SF, S0, REJ, etc.)
            flags = str(packet_data.get('flags', 'SF'))
            flag_str = 'SF'
            flags_upper = flags.upper()
            if 'S' in flags_upper and 'A' not in flags_upper and 'F' not in flags_upper:
                flag_str = 'S0'  # SYN without ACK = connection not established
            elif 'R' in flags_upper:
                flag_str = 'REJ'  # RST = rejected
            elif 'S' in flags_upper and 'A' in flags_upper:
                flag_str = 'SF'   # SYN+ACK = normal established
                
            # Map destination port to service
            dst_port = int(packet_data.get('dst_port', 0))
            service_str = 'other'
            if protocol == 'tcp':
                if dst_port == 80 or dst_port == 8080:
                    service_str = 'http'
                elif dst_port == 443:
                    service_str = 'http_443'
                elif dst_port == 21:
                    service_str = 'ftp'
                elif dst_port == 20:
                    service_str = 'ftp_data'
                elif dst_port == 25:
                    service_str = 'smtp'
                elif dst_port == 22:
                    service_str = 'ssh'
            elif protocol == 'udp':
                if dst_port == 53:
                    service_str = 'domain'
            elif protocol == 'icmp':
                service_str = 'ecr_i'
                
            # Construct standard 41-feature dictionary
            raw_features = {
                "duration": float(packet_data.get('duration', 0)),
                "protocol_type": protocol,
                "service": service_str,
                "flag": flag_str,
                "src_bytes": float(packet_data.get('packet_size', 0)),
                "dst_bytes": 0.0,
                "land": 0.0,
                "wrong_fragment": 0.0,
                "urgent": 0.0,
                "hot": 0.0,
                "num_failed_logins": 0.0,
                "logged_in": 0.0,
                "num_compromised": 0.0,
                "root_shell": 0.0,
                "su_attempted": 0.0,
                "num_root": 0.0,
                "num_file_creations": 0.0,
                "num_shells": 0.0,
                "num_access_files": 0.0,
                "num_outbound_cmds": 0.0,
                "is_host_login": 0.0,
                "is_guest_login": 0.0,
                "count": float(packet_data.get('packet_rate', 1.0)),
                "srv_count": 1.0,
                "serror_rate": 0.0,
                "srv_serror_rate": 0.0,
                "rerror_rate": 0.0,
                "srv_rerror_rate": 0.0,
                "same_srv_rate": 1.0,
                "diff_srv_rate": 0.0,
                "srv_diff_host_rate": 0.0,
                "dst_host_count": 1.0,
                "dst_host_srv_count": 1.0,
                "dst_host_same_srv_rate": 1.0,
                "dst_host_diff_srv_rate": 0.0,
                "dst_host_same_src_port_rate": 1.0,
                "dst_host_srv_diff_host_rate": 0.0,
                "dst_host_serror_rate": 0.0,
                "dst_host_srv_serror_rate": 0.0,
                "dst_host_rerror_rate": 0.0,
                "dst_host_srv_rerror_rate": 0.0
            }
            
        # 2. Align and encode columns
        aligned_features = []
        for col in self.feature_columns:
            val = raw_features.get(col, 0)
            
            # Encode categorical features if encoders are loaded
            if col in ['protocol_type', 'service', 'flag']:
                le = self.encoders.get(col) if self.encoders else None
                if le:
                    val_str = str(val).strip()
                    if col == 'protocol_type':
                        val_str = val_str.lower()
                    
                    if val_str in le.classes_:
                        val = le.transform([val_str])[0]
                    elif 'unknown' in le.classes_:
                        val = le.transform(['unknown'])[0]
                    else:
                        val = le.transform([le.classes_[0]])[0]
                else:
                    val = 0
            else:
                try:
                    val = float(val)
                except (ValueError, TypeError):
                    val = 0.0
            aligned_features.append(val)
            
        import pandas as pd
        aligned_df = pd.DataFrame([dict(zip(self.feature_columns, aligned_features))])
        
        # 3. Scale features if scaler is loaded
        if self.scaler:
            try:
                scaled = self.scaler.transform(aligned_df)
                return scaled
            except Exception as e:
                logger.error(f"Scaling error: {str(e)}")
                return aligned_df.values
        return aligned_df.values
    
    def predict(self, features: Any) -> Tuple[str, float]:
        """
        Make prediction on packet features
        
        Args:
            features: Dictionary of raw packet data OR pre-extracted numpy array
            
        Returns:
            Tuple of (prediction_label, confidence_score)
        """
        if not self.is_loaded or self.model is None:
            return "BENIGN", 0.5
        
        try:
            # 1. Preprocess if it is a dictionary
            if isinstance(features, dict):
                X = self._align_and_preprocess(features)
            elif isinstance(features, np.ndarray):
                # Ensure correct shape
                if features.ndim == 1:
                    features = features.reshape(1, -1)
                
                # Check for feature shape mismatch
                if features.shape[1] != self.model.n_features_in_:
                    logger.warning(
                        f"Numpy array feature size mismatch: expected {self.model.n_features_in_}, "
                        f"got {features.shape[1]}. Attempting fallback prediction."
                    )
                    return "BENIGN", 0.5
                X = features
            else:
                logger.error(f"Unsupported features type: {type(features)}")
                return "BENIGN", 0.5
            
            # 2. Predict
            prediction = self.model.predict(X)[0]
            probabilities = self.model.predict_proba(X)[0]
            
            # Get confidence and label
            confidence = max(probabilities)
            
            # Decode predictions if label encoder is loaded
            if self.label_encoder:
                label_name = self.label_encoder.inverse_transform([prediction])[0]
                # Label categories: 'Normal', 'DoS', 'Probe', 'R2L', 'U2R'
                label = "BENIGN" if str(label_name).lower() in ["normal", "benign"] else "MALICIOUS"
            else:
                label = "MALICIOUS" if prediction == 1 else "BENIGN"
            
            return label, float(confidence)
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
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
    def extract_features(packet_data: Dict) -> Dict:
        """
        Returns the raw packet data dictionary.
        Alignment and preprocessing will be handled by the MLModel.
        """
        return packet_data
    
    @staticmethod
    def extract_features_batch(packets_data: List[Dict]) -> List[Dict]:
        """
        Returns raw packets batch directly.
        """
        return packets_data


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
