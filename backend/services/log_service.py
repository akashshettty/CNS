"""
Encrypted Log Service
Handles encryption/decryption of audit logs and attack details
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy import desc

from backend.models import db, EncryptedLog, Prediction
from backend.utils import get_encryption_manager

logger = logging.getLogger(__name__)


class EncryptedLogService:
    """Service for managing encrypted audit logs"""
    
    def __init__(self):
        """Initialize log service"""
        self.encryption = get_encryption_manager()
    
    def create_log(self, prediction_id: int, attack_type: str,
                  ip_info: Dict, details: Dict, log_level: str = 'INFO') -> EncryptedLog:
        """
        Create encrypted log entry
        
        Args:
            prediction_id: Associated prediction ID
            attack_type: Type of attack detected
            ip_info: Dictionary with src_ip, dst_ip
            details: Additional log details
            log_level: Log level (DEBUG, INFO, WARNING, ERROR)
            
        Returns:
            EncryptedLog record
        """
        # Encrypt sensitive data
        encrypted_ip = self.encryption.encrypt(ip_info)
        encrypted_attack = self.encryption.encrypt(attack_type)
        encrypted_details = self.encryption.encrypt(details)
        
        log = EncryptedLog(
            prediction_id=prediction_id,
            encrypted_ip_info=encrypted_ip,
            encrypted_attack_type=encrypted_attack,
            encrypted_details=encrypted_details,
            log_level=log_level
        )
        
        db.session.add(log)
        db.session.commit()
        
        logger.info(f"Encrypted log created for prediction {prediction_id}")
        
        return log
    
    def get_log(self, log_id: int, decrypt: bool = True) -> Optional[Dict]:
        """
        Get log entry, optionally decrypted
        
        Args:
            log_id: Log ID
            decrypt: Whether to decrypt
            
        Returns:
            Log dictionary or None
        """
        log = EncryptedLog.query.get(log_id)
        if not log:
            return None
        
        result = log.to_dict()
        
        if decrypt:
            try:
                decrypted_data = {
                    'ip_info': self.encryption.decrypt_to_dict(log.encrypted_ip_info),
                    'attack_type': self.encryption.decrypt(log.encrypted_attack_type),
                    'details': self.encryption.decrypt_to_dict(log.encrypted_details)
                }
                result['data'] = decrypted_data
            except Exception as e:
                logger.error(f"Decryption error for log {log_id}: {str(e)}")
                result['data'] = None
                result['decryption_error'] = True
        
        return result
    
    def get_logs_for_prediction(self, prediction_id: int,
                               decrypt: bool = True) -> List[Dict]:
        """
        Get all logs for a prediction
        
        Args:
            prediction_id: Prediction ID
            decrypt: Whether to decrypt
            
        Returns:
            List of log dictionaries
        """
        logs = EncryptedLog.query.filter_by(prediction_id=prediction_id).all()
        
        results = []
        for log in logs:
            log_dict = log.to_dict()
            if decrypt:
                try:
                    log_dict['data'] = {
                        'ip_info': self.encryption.decrypt_to_dict(log.encrypted_ip_info),
                        'attack_type': self.encryption.decrypt(log.encrypted_attack_type),
                        'details': self.encryption.decrypt_to_dict(log.encrypted_details)
                    }
                except Exception as e:
                    logger.error(f"Decryption error: {str(e)}")
            results.append(log_dict)
        
        return results
    
    def get_logs(self, limit: int = 100, skip: int = 0,
                decrypt: bool = False) -> List[Dict]:
        """
        Get recent logs
        
        Args:
            limit: Number of logs to return
            skip: Number to skip
            decrypt: Whether to decrypt
            
        Returns:
            List of log dictionaries
        """
        logs = EncryptedLog.query.order_by(desc(EncryptedLog.created_at))\
                                  .limit(limit).offset(skip).all()
        
        results = []
        for log in logs:
            log_dict = log.to_dict()
            if decrypt:
                try:
                    log_dict['data'] = {
                        'ip_info': self.encryption.decrypt_to_dict(log.encrypted_ip_info),
                        'attack_type': self.encryption.decrypt(log.encrypted_attack_type),
                        'details': self.encryption.decrypt_to_dict(log.encrypted_details)
                    }
                except Exception as e:
                    logger.error(f"Decryption error: {str(e)}")
            results.append(log_dict)
        
        return results
    
    def search_logs(self, search_term: str, limit: int = 50) -> List[Dict]:
        """
        Search logs (unencrypted metadata only)
        
        Args:
            search_term: Search term
            limit: Max results
            
        Returns:
            List of matching logs
        """
        # Search only works on unencrypted fields
        logs = EncryptedLog.query.filter(
            EncryptedLog.log_level.contains(search_term)
        ).limit(limit).all()
        
        return [log.to_dict() for log in logs]
    
    def cleanup_old_logs(self, retention_days: int = 90) -> int:
        """
        Delete logs older than retention period
        
        Args:
            retention_days: Days to retain
            
        Returns:
            Number of deleted logs
        """
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        deleted = EncryptedLog.query.filter(
            EncryptedLog.created_at < cutoff_date
        ).delete()
        
        db.session.commit()
        
        logger.info(f"Deleted {deleted} old logs (retention: {retention_days} days)")
        
        return deleted
    
    def get_attack_summary(self, days: int = 7) -> Dict:
        """
        Get summary of attacks in time period
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Summary dictionary
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        logs = EncryptedLog.query.filter(
            EncryptedLog.created_at >= cutoff_date
        ).all()
        
        attack_types = {}
        log_levels = {}
        
        for log in logs:
            try:
                attack_type = self.encryption.decrypt(log.encrypted_attack_type)
                attack_types[attack_type] = attack_types.get(attack_type, 0) + 1
            except:
                pass
            
            log_level = log.log_level
            log_levels[log_level] = log_levels.get(log_level, 0) + 1
        
        return {
            'period_days': days,
            'total_logs': len(logs),
            'attack_types': attack_types,
            'log_levels': log_levels
        }


# Global service instance
_log_service = None


def get_log_service() -> EncryptedLogService:
    """Get or create log service instance"""
    global _log_service
    if _log_service is None:
        _log_service = EncryptedLogService()
    return _log_service
