"""
Unified Traffic Processing Service
Manages both dataset simulation and real-time packet capture modes
"""
import logging
from typing import Dict, Optional, Callable
from enum import Enum

from backend.services.traffic_mode_manager import get_traffic_mode_manager
from backend.services.dataset_simulator import get_dataset_simulator
from backend.services.realtime_capture import get_real_time_capture

logger = logging.getLogger(__name__)


class UnifiedTrafficService:
    """Unified service for traffic generation and processing"""
    
    def __init__(self):
        """Initialize unified traffic service"""
        self.mode_manager = get_traffic_mode_manager()
        self.dataset_sim = get_dataset_simulator()
        self.realtime_capture = get_real_time_capture()
        self.processing_callbacks = []
        
        logger.info("✓ Unified Traffic Service initialized")
    
    def switch_mode(self, mode: str) -> Dict:
        """
        Switch between traffic modes
        
        Args:
            mode: 'dataset_simulation' or 'real_time_capture'
            
        Returns:
            Status dictionary
        """
        try:
            # Stop current mode
            if self.mode_manager.is_active:
                self.stop_traffic()
            
            # Switch mode
            success = self.mode_manager.set_mode(mode)
            
            if not success:
                return {
                    'success': False,
                    'error': f'Invalid mode: {mode}',
                    'current_mode': self.mode_manager.get_current_mode()
                }
            
            logger.info(f"✓ Traffic mode switched to: {mode}")
            
            return {
                'success': True,
                'current_mode': mode,
                'message': f'Switched to {mode}'
            }
        
        except Exception as e:
            logger.error(f"Error switching mode: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'current_mode': self.mode_manager.get_current_mode()
            }
    
    def start_traffic(self) -> Dict:
        """
        Start traffic generation/capture based on current mode
        
        Returns:
            Status dictionary
        """
        try:
            if self.mode_manager.is_active:
                return {
                    'success': False,
                    'error': 'Traffic already running',
                    'current_mode': self.mode_manager.get_current_mode()
                }
            
            self.mode_manager.start()
            
            if self.mode_manager.is_dataset_mode():
                # Start dataset simulation
                # Register processing callbacks
                for callback in self.processing_callbacks:
                    self.dataset_sim.register_callback(callback)
                
                self.dataset_sim.start()
                logger.info("✓ Dataset simulation started")
            
            elif self.mode_manager.is_realtime_mode():
                # Start real-time capture
                for callback in self.processing_callbacks:
                    self.realtime_capture.register_callback(callback)
                
                self.realtime_capture.start()
                logger.info("✓ Real-time capture started")
            
            return {
                'success': True,
                'current_mode': self.mode_manager.get_current_mode(),
                'message': 'Traffic generation started'
            }
        
        except Exception as e:
            logger.error(f"Error starting traffic: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def stop_traffic(self) -> Dict:
        """
        Stop traffic generation/capture
        
        Returns:
            Status dictionary
        """
        try:
            self.mode_manager.stop()
            
            if self.mode_manager.is_dataset_mode():
                self.dataset_sim.stop()
            elif self.mode_manager.is_realtime_mode():
                self.realtime_capture.stop()
            
            logger.info("✓ Traffic stopped")
            
            return {
                'success': True,
                'current_mode': self.mode_manager.get_current_mode(),
                'message': 'Traffic generation stopped'
            }
        
        except Exception as e:
            logger.error(f"Error stopping traffic: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_next_packet(self) -> Optional[Dict]:
        """
        Get next packet from current mode
        
        Returns:
            Packet data or None
        """
        try:
            if not self.mode_manager.is_active:
                return None
            
            if self.mode_manager.is_dataset_mode():
                return self.dataset_sim.get_next_packet()
            elif self.mode_manager.is_realtime_mode():
                return self.realtime_capture.get_next_packet(timeout=0.1)
            
            return None
        
        except Exception as e:
            logger.error(f"Error getting packet: {str(e)}")
            return None
    
    def register_packet_callback(self, callback: Callable):
        """Register callback for packet processing"""
        self.processing_callbacks.append(callback)
        
        # Register with active services
        if self.dataset_sim:
            self.dataset_sim.register_callback(callback)
        if self.realtime_capture:
            self.realtime_capture.register_callback(callback)
    
    def set_simulation_rate(self, rate: int) -> Dict:
        """
        Set packet generation rate for dataset mode
        
        Args:
            rate: Packets per second (1-1000)
            
        Returns:
            Status dictionary
        """
        try:
            if not self.mode_manager.is_dataset_mode():
                return {
                    'success': False,
                    'error': 'Only available in dataset simulation mode'
                }
            
            self.dataset_sim.set_generation_rate(rate)
            
            return {
                'success': True,
                'generation_rate': rate
            }
        
        except Exception as e:
            logger.error(f"Error setting rate: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_status(self) -> Dict:
        """Get comprehensive status"""
        mode = self.mode_manager.get_current_mode()
        
        status = {
            'current_mode': mode,
            'is_active': self.mode_manager.is_active,
            'mode_stats': self.mode_manager.get_stats()
        }
        
        if mode == 'dataset_simulation':
            status['mode_details'] = self.dataset_sim.get_stats()
        elif mode == 'real_time_capture':
            status['mode_details'] = self.realtime_capture.get_stats()
        
        return status
    
    def configure_interface(self, interface: str) -> Dict:
        """
        Configure network interface for real-time capture
        
        Args:
            interface: Network interface name (e.g., 'eth0', 'wlan0')
            
        Returns:
            Status dictionary
        """
        try:
            if self.mode_manager.is_active:
                return {
                    'success': False,
                    'error': 'Cannot change interface while traffic is running'
                }
            
            # Create new capture instance with specified interface
            from backend.services.realtime_capture import RealTimePacketCapture
            self.realtime_capture = RealTimePacketCapture(interface=interface)
            
            return {
                'success': True,
                'message': f'Interface configured: {interface}'
            }
        
        except Exception as e:
            logger.error(f"Error configuring interface: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }


# Singleton instance
_unified_traffic_service = None


def get_unified_traffic_service() -> UnifiedTrafficService:
    """Get unified traffic service instance"""
    global _unified_traffic_service
    if _unified_traffic_service is None:
        _unified_traffic_service = UnifiedTrafficService()
    return _unified_traffic_service
