"""
Traffic Mode Manager
Handles switching between dataset simulation and real-time packet capture modes
"""
import logging
from enum import Enum
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class TrafficMode(Enum):
    """Traffic capture modes"""
    DATASET_SIMULATION = "dataset_simulation"
    REAL_TIME_CAPTURE = "real_time_capture"


class TrafficModeManager:
    """Manages traffic mode and provides unified interface"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TrafficModeManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.current_mode = TrafficMode.DATASET_SIMULATION
            self.mode_started_at = datetime.utcnow()
            self.packet_count = 0
            self.is_active = False
            self.initialized = True
            logger.info("✓ Traffic Mode Manager initialized")
    
    def set_mode(self, mode: str) -> bool:
        """
        Set traffic mode
        
        Args:
            mode: 'dataset_simulation' or 'real_time_capture'
            
        Returns:
            True if successful
        """
        try:
            # Validate mode
            if mode == "dataset_simulation":
                self.current_mode = TrafficMode.DATASET_SIMULATION
            elif mode == "real_time_capture":
                self.current_mode = TrafficMode.REAL_TIME_CAPTURE
            else:
                logger.error(f"Invalid mode: {mode}")
                return False
            
            self.mode_started_at = datetime.utcnow()
            self.packet_count = 0
            logger.info(f"✓ Traffic mode switched to: {self.current_mode.value}")
            return True
        
        except Exception as e:
            logger.error(f"Error setting mode: {str(e)}")
            return False
    
    def get_current_mode(self) -> str:
        """Get current traffic mode"""
        return self.current_mode.value
    
    def is_dataset_mode(self) -> bool:
        """Check if in dataset simulation mode"""
        return self.current_mode == TrafficMode.DATASET_SIMULATION
    
    def is_realtime_mode(self) -> bool:
        """Check if in real-time capture mode"""
        return self.current_mode == TrafficMode.REAL_TIME_CAPTURE
    
    def start(self):
        """Start traffic generation"""
        self.is_active = True
        self.mode_started_at = datetime.utcnow()
        self.packet_count = 0
        logger.info(f"✓ Traffic generation started in {self.current_mode.value} mode")
    
    def stop(self):
        """Stop traffic generation"""
        self.is_active = False
        logger.info("✓ Traffic generation stopped")
    
    def increment_packet_count(self):
        """Increment packet counter"""
        self.packet_count += 1
    
    def get_stats(self) -> Dict:
        """Get current mode statistics"""
        uptime = (datetime.utcnow() - self.mode_started_at).total_seconds()
        packet_rate = self.packet_count / uptime if uptime > 0 else 0
        
        return {
            'current_mode': self.current_mode.value,
            'is_active': self.is_active,
            'packet_count': self.packet_count,
            'packet_rate': round(packet_rate, 2),
            'uptime_seconds': round(uptime, 2),
            'mode_started_at': self.mode_started_at.isoformat()
        }
    
    def reset(self):
        """Reset statistics"""
        self.packet_count = 0
        self.mode_started_at = datetime.utcnow()


# Singleton instance
_traffic_mode_manager = None


def get_traffic_mode_manager() -> TrafficModeManager:
    """Get traffic mode manager instance"""
    global _traffic_mode_manager
    if _traffic_mode_manager is None:
        _traffic_mode_manager = TrafficModeManager()
    return _traffic_mode_manager
