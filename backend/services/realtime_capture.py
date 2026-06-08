"""
Real-Time Packet Capture Service
Enhanced packet capture with feature extraction for ML
"""
import threading
import time
from collections import defaultdict, deque
from datetime import datetime
from typing import Dict, List, Callable, Optional
import logging
from queue import Queue, Empty
import json
import struct

try:
    from scapy.all import sniff, IP, TCP, UDP, ICMP, Raw
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

logger = logging.getLogger(__name__)


class PacketFeatureExtractor:
    """Extracts features from captured packets for ML model"""
    
    @staticmethod
    def extract_features(packet_data: Dict) -> Dict:
        """
        Extract ML features from packet data
        
        Args:
            packet_data: Raw packet information
            
        Returns:
            Feature vector dictionary
        """
        try:
            # Extract basic features
            features = {
                'src_ip': packet_data.get('src_ip', '0.0.0.0'),
                'dst_ip': packet_data.get('dst_ip', '0.0.0.0'),
                'src_port': int(packet_data.get('src_port', 0)),
                'dst_port': int(packet_data.get('dst_port', 0)),
                'protocol': packet_data.get('protocol', 'OTHER'),
                'packet_size': int(packet_data.get('packet_size', 0)),
                'timestamp': packet_data.get('timestamp', datetime.utcnow().isoformat())
            }
            
            # Calculate derived features
            features['source_port_num'] = features['src_port']
            features['destination_port_num'] = features['dst_port']
            features['protocol_number'] = PacketFeatureExtractor._protocol_to_number(features['protocol'])
            features['total_length'] = features['packet_size']
            features['packet_rate'] = 1.0  # Will be calculated by engine
            
            # Port-based features
            features['is_privileged_port'] = 1 if features['dst_port'] < 1024 else 0
            features['port_scan_indicator'] = 0
            
            return features
        
        except Exception as e:
            logger.error(f"Feature extraction error: {str(e)}")
            return {}
    
    @staticmethod
    def _protocol_to_number(protocol_str: str) -> int:
        """Convert protocol string to number"""
        protocol_map = {
            'TCP': 6,
            'UDP': 17,
            'ICMP': 1,
            'OTHER': 0
        }
        return protocol_map.get(protocol_str.upper(), 0)


class RealTimePacketCapture:
    """Captures and processes real network packets"""
    
    def __init__(self, interface: Optional[str] = None, buffer_size: int = 1000):
        """
        Initialize real-time packet capture
        
        Args:
            interface: Network interface to sniff on (None = default)
            buffer_size: Maximum packets to buffer
        """
        self.interface = interface
        self.buffer_size = buffer_size
        self.packet_queue = Queue(maxsize=buffer_size)
        self.is_capturing = False
        self.capture_thread = None
        self.packet_count = 0
        self.start_time = None
        
        # Per-IP statistics
        self.ip_stats = defaultdict(lambda: {
            'packet_count': 0,
            'total_bytes': 0,
            'port_attempts': set(),
            'protocols': defaultdict(int),
            'last_seen': None
        })
        
        # Packet history for rate calculation
        self.packet_timestamps = deque(maxlen=1000)
        self.callbacks = []
        
        logger.info(f"✓ Real-time packet capture initialized (interface: {interface or 'default'})")
    
    def start(self):
        """Start packet capture"""
        if self.is_capturing:
            logger.warning("Capture already running")
            return
        
        self.is_capturing = True
        self.start_time = datetime.utcnow()
        self.packet_count = 0
        
        self.capture_thread = threading.Thread(
            target=self._capture_loop,
            daemon=True
        )
        self.capture_thread.start()
        logger.info("✓ Real-time packet capture started")
    
    def stop(self):
        """Stop packet capture"""
        self.is_capturing = False
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        logger.info("✓ Real-time packet capture stopped")
    
    def _capture_loop(self):
        """Main packet capture loop"""
        if SCAPY_AVAILABLE:
            try:
                sniff(
                    prn=self._process_packet,
                    iface=self.interface,
                    store=False,
                    stop_filter=lambda x: not self.is_capturing,
                    timeout=1
                )
            except PermissionError:
                logger.error("Permission denied. Run with administrator/sudo privileges for real packet capture.")
            except Exception as e:
                logger.error(f"Capture error: {str(e)}")
                self.is_capturing = False
        else:
            logger.warning("Scapy not available. Real-time capture disabled.")
    
    def _process_packet(self, packet):
        """
        Process captured packet
        
        Args:
            packet: Scapy packet object
        """
        try:
            packet_data = self._extract_packet_data(packet)
            if not packet_data:
                return
            
            # Extract features for ML
            features = PacketFeatureExtractor.extract_features(packet_data)
            
            # Update statistics
            src_ip = packet_data.get('src_ip')
            dst_port = packet_data.get('dst_port', 0)
            
            self.ip_stats[src_ip]['packet_count'] += 1
            self.ip_stats[src_ip]['total_bytes'] += packet_data.get('packet_size', 0)
            self.ip_stats[src_ip]['port_attempts'].add(dst_port)
            self.ip_stats[src_ip]['protocols'][packet_data.get('protocol', 'OTHER')] += 1
            self.ip_stats[src_ip]['last_seen'] = datetime.utcnow().isoformat()
            
            # Track packet timestamps for rate calculation
            now = time.time()
            self.packet_timestamps.append(now)
            
            self.packet_count += 1
            
            # Queue packet
            try:
                self.packet_queue.put_nowait(features)
            except:
                pass  # Queue full, drop packet
            
            # Call callbacks
            for callback in self.callbacks:
                try:
                    callback(features)
                except Exception as e:
                    logger.error(f"Callback error: {str(e)}")
        
        except Exception as e:
            logger.debug(f"Packet processing error: {str(e)}")
    
    def _extract_packet_data(self, packet) -> Optional[Dict]:
        """
        Extract packet data from Scapy packet object
        
        Args:
            packet: Scapy packet object
            
        Returns:
            Dictionary with packet information or None
        """
        try:
            if not packet.haslayer(IP):
                return None
            
            ip_layer = packet[IP]
            src_ip = ip_layer.src
            dst_ip = ip_layer.dst
            protocol = ip_layer.proto
            packet_size = len(packet)
            
            # Determine protocol name
            protocol_name = 'OTHER'
            src_port = 0
            dst_port = 0
            
            if packet.haslayer(TCP):
                protocol_name = 'TCP'
                tcp_layer = packet[TCP]
                src_port = tcp_layer.sport
                dst_port = tcp_layer.dport
            elif packet.haslayer(UDP):
                protocol_name = 'UDP'
                udp_layer = packet[UDP]
                src_port = udp_layer.sport
                dst_port = udp_layer.dport
            elif packet.haslayer(ICMP):
                protocol_name = 'ICMP'
            
            return {
                'src_ip': src_ip,
                'dst_ip': dst_ip,
                'src_port': src_port,
                'dst_port': dst_port,
                'protocol': protocol_name,
                'packet_size': packet_size,
                'timestamp': datetime.utcnow().isoformat()
            }
        
        except Exception as e:
            logger.debug(f"Packet extraction error: {str(e)}")
            return None
    
    def get_next_packet(self, timeout: float = 1.0) -> Optional[Dict]:
        """Get next packet from queue"""
        try:
            return self.packet_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def register_callback(self, callback: Callable):
        """Register callback for packet processing"""
        self.callbacks.append(callback)
    
    def get_packet_rate(self) -> float:
        """Calculate current packet rate"""
        if len(self.packet_timestamps) < 2:
            return 0.0
        
        time_window = 5  # seconds
        now = time.time()
        recent_packets = [ts for ts in self.packet_timestamps if now - ts < time_window]
        
        if len(recent_packets) == 0:
            return 0.0
        
        time_span = now - recent_packets[0]
        if time_span == 0:
            return 0.0
        
        return len(recent_packets) / time_span
    
    def get_ip_stats(self, src_ip: Optional[str] = None) -> Dict:
        """Get statistics for IP(s)"""
        if src_ip:
            return dict(self.ip_stats.get(src_ip, {}))
        else:
            return {ip: dict(stats) for ip, stats in self.ip_stats.items()}
    
    def get_stats(self) -> Dict:
        """Get capture statistics"""
        uptime = (datetime.utcnow() - self.start_time).total_seconds() if self.start_time else 0
        packet_rate = self.get_packet_rate()
        
        return {
            'is_capturing': self.is_capturing,
            'total_packets': self.packet_count,
            'packet_rate': round(packet_rate, 2),
            'uptime_seconds': round(uptime, 2),
            'unique_ips': len(self.ip_stats),
            'queue_size': self.packet_queue.qsize()
        }
    
    def clear_stats(self):
        """Clear statistics"""
        self.ip_stats.clear()
        self.packet_timestamps.clear()
        self.packet_count = 0
        self.start_time = datetime.utcnow()


# Singleton instance
_real_time_capture = None


def get_real_time_capture(interface: Optional[str] = None) -> RealTimePacketCapture:
    """Get real-time packet capture instance"""
    global _real_time_capture
    if _real_time_capture is None:
        _real_time_capture = RealTimePacketCapture(interface)
    return _real_time_capture
