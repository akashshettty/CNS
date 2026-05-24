"""
Packet Capture Service
Uses Scapy to capture and process network packets
"""
import threading
import time
from collections import defaultdict, deque
from datetime import datetime
from typing import Dict, List, Callable, Optional
import logging
from queue import Queue, Empty
import json

try:
    from scapy.all import sniff, IP, TCP, UDP, ICMP, Raw
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False
    logging.warning("Scapy not installed. Packet capture will use simulated data.")

logger = logging.getLogger(__name__)


class PacketSniffer:
    """Captures and processes network packets"""
    
    def __init__(self, interface: Optional[str] = None, buffer_size: int = 1000):
        """
        Initialize packet sniffer
        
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
        logger.info("✓ Packet capture started")
    
    def stop(self):
        """Stop packet capture"""
        self.is_capturing = False
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        logger.info("✓ Packet capture stopped")
    
    def _capture_loop(self):
        """Main packet capture loop"""
        if SCAPY_AVAILABLE:
            try:
                sniff(
                    prn=self._process_packet,
                    iface=self.interface,
                    store=False,
                    stop_filter=lambda x: not self.is_capturing
                )
            except Exception as e:
                logger.error(f"Capture error: {str(e)}")
                self.is_capturing = False
        else:
            # Simulated capture for development
            self._simulated_capture()
    
    def _process_packet(self, packet):
        """
        Process captured packet
        
        Args:
            packet: Scapy packet object
        """
        try:
            packet_data = self._extract_packet_data(packet)
            
            # Add to queue
            try:
                self.packet_queue.put_nowait(packet_data)
            except:
                # Queue full, skip
                pass
            
            # Update statistics
            self._update_stats(packet_data)
            
            # Call callbacks
            self._trigger_callbacks(packet_data)
            
            self.packet_count += 1
            self.packet_timestamps.append(time.time())
        except Exception as e:
            logger.error(f"Error processing packet: {str(e)}")
    
    def _simulated_capture(self):
        """
        Simulate packet capture for development/testing
        """
        import random
        
        common_ips_src = [
            '192.168.1.100', '192.168.1.101', '192.168.1.102',
            '10.0.0.50', '10.0.0.51', '172.16.0.10'
        ]
        common_ips_dst = [
            '8.8.8.8', '1.1.1.1', '93.184.216.34',
            '192.168.1.1', '10.0.0.1'
        ]
        
        while self.is_capturing:
            packet_data = {
                'src_ip': random.choice(common_ips_src),
                'dst_ip': random.choice(common_ips_dst),
                'src_port': random.randint(49152, 65535),
                'dst_port': random.choice([80, 443, 22, 23, 25, 53, 3306, 5432, 27017]),
                'protocol': random.choice(['TCP', 'UDP', 'ICMP']),
                'packet_size': random.randint(40, 1500),
                'flags': random.choice(['S', 'SA', 'A', 'F', 'R', '']),
                'payload': bytes(random.getrandbits(8) for _ in range(random.randint(0, 100))),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # Occasionally generate malicious patterns
            if random.random() < 0.05:  # 5% malicious
                packet_data['dst_port'] = random.choice([445, 139, 135, 1433])
                packet_data['packet_size'] = random.randint(500, 1500)
            
            self._process_packet(packet_data)
            time.sleep(random.uniform(0.01, 0.1))
    
    def _extract_packet_data(self, packet) -> Dict:
        """
        Extract relevant data from Scapy packet
        
        Args:
            packet: Scapy packet object
            
        Returns:
            Dictionary with packet data
        """
        packet_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'packet_size': len(packet),
            'src_ip': '0.0.0.0',
            'dst_ip': '0.0.0.0',
            'src_port': 0,
            'dst_port': 0,
            'protocol': 'IP',
            'flags': '',
            'payload': b''
        }
        
        try:
            if IP in packet:
                packet_data['src_ip'] = packet[IP].src
                packet_data['dst_ip'] = packet[IP].dst
                packet_data['protocol'] = self._get_protocol_name(packet[IP].proto)
            
            if TCP in packet:
                packet_data['src_port'] = packet[TCP].sport
                packet_data['dst_port'] = packet[TCP].dport
                packet_data['flags'] = self._get_tcp_flags(packet[TCP].flags)
            
            if UDP in packet:
                packet_data['src_port'] = packet[UDP].sport
                packet_data['dst_port'] = packet[UDP].dport
            
            if Raw in packet:
                packet_data['payload'] = bytes(packet[Raw].load)
        except Exception as e:
            logger.debug(f"Error extracting packet data: {str(e)}")
        
        return packet_data
    
    def _get_protocol_name(self, protocol_num: int) -> str:
        """Get protocol name from number"""
        protocols = {6: 'TCP', 17: 'UDP', 1: 'ICMP'}
        return protocols.get(protocol_num, f'OTHER({protocol_num})')
    
    def _get_tcp_flags(self, flags) -> str:
        """Extract TCP flags"""
        flag_names = ''
        if flags & 0x02:  # SYN
            flag_names += 'S'
        if flags & 0x01:  # FIN
            flag_names += 'F'
        if flags & 0x04:  # RST
            flag_names += 'R'
        if flags & 0x10:  # ACK
            flag_names += 'A'
        return flag_names
    
    def _update_stats(self, packet_data: Dict):
        """Update IP statistics"""
        src_ip = packet_data['src_ip']
        stats = self.ip_stats[src_ip]
        
        stats['packet_count'] += 1
        stats['total_bytes'] += packet_data['packet_size']
        stats['port_attempts'].add(packet_data['dst_port'])
        stats['protocols'][packet_data['protocol']] += 1
        stats['last_seen'] = datetime.utcnow()
    
    def _trigger_callbacks(self, packet_data: Dict):
        """Trigger registered callbacks"""
        for callback in self.callbacks:
            try:
                callback(packet_data)
            except Exception as e:
                logger.error(f"Callback error: {str(e)}")
    
    def register_callback(self, callback: Callable):
        """Register packet processing callback"""
        self.callbacks.append(callback)
    
    def get_packets(self, count: int = None) -> List[Dict]:
        """
        Get buffered packets
        
        Args:
            count: Number of packets to retrieve (None = all)
            
        Returns:
            List of packet dictionaries
        """
        packets = []
        while True:
            try:
                packet = self.packet_queue.get_nowait()
                packets.append(packet)
                if count and len(packets) >= count:
                    break
            except Empty:
                break
        
        return packets
    
    def get_packet_rate(self) -> float:
        """
        Get current packet rate (packets per second)
        
        Returns:
            Packets per second
        """
        if len(self.packet_timestamps) < 2:
            return 0.0
        
        time_window = self.packet_timestamps[-1] - self.packet_timestamps[0]
        if time_window == 0:
            return 0.0
        
        return len(self.packet_timestamps) / time_window
    
    def get_statistics(self) -> Dict:
        """
        Get capture statistics
        
        Returns:
            Dictionary with statistics
        """
        uptime = (datetime.utcnow() - self.start_time).total_seconds() if self.start_time else 0
        
        return {
            'is_capturing': self.is_capturing,
            'packet_count': self.packet_count,
            'packet_rate': self.get_packet_rate(),
            'uptime_seconds': uptime,
            'unique_src_ips': len(self.ip_stats),
            'queued_packets': self.packet_queue.qsize()
        }


# Global sniffer instance
_packet_sniffer = None


def get_packet_sniffer(interface: str = None, buffer_size: int = 1000) -> PacketSniffer:
    """Get or create packet sniffer instance"""
    global _packet_sniffer
    if _packet_sniffer is None:
        _packet_sniffer = PacketSniffer(interface, buffer_size)
    return _packet_sniffer
