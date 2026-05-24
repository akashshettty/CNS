"""
Data Validators and Utilities
"""
import re
import ipaddress
from typing import Dict, Tuple, List


class DataValidator:
    """Validates network data and user inputs"""
    
    @staticmethod
    def is_valid_ip(ip: str) -> bool:
        """
        Validate IP address (IPv4 or IPv6)
        
        Args:
            ip: IP address string
            
        Returns:
            True if valid, False otherwise
        """
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_port(port: int) -> bool:
        """
        Validate port number
        
        Args:
            port: Port number
            
        Returns:
            True if valid (1-65535), False otherwise
        """
        try:
            port_int = int(port)
            return 1 <= port_int <= 65535
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_valid_protocol(protocol: str) -> bool:
        """
        Validate protocol name
        
        Args:
            protocol: Protocol name (TCP, UDP, ICMP, etc.)
            
        Returns:
            True if valid, False otherwise
        """
        valid_protocols = ['TCP', 'UDP', 'ICMP', 'IP', 'IPv4', 'IPv6']
        return protocol.upper() in valid_protocols
    
    @staticmethod
    def validate_packet_data(packet_data: Dict) -> Tuple[bool, str]:
        """
        Validate packet data structure
        
        Args:
            packet_data: Packet data dictionary
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_fields = ['src_ip', 'dst_ip', 'protocol', 'src_port', 'dst_port', 'packet_size']
        
        for field in required_fields:
            if field not in packet_data:
                return False, f"Missing required field: {field}"
        
        # Validate IPs
        if not DataValidator.is_valid_ip(packet_data['src_ip']):
            return False, f"Invalid source IP: {packet_data['src_ip']}"
        
        if not DataValidator.is_valid_ip(packet_data['dst_ip']):
            return False, f"Invalid destination IP: {packet_data['dst_ip']}"
        
        # Validate ports
        if not DataValidator.is_valid_port(packet_data['src_port']):
            return False, f"Invalid source port: {packet_data['src_port']}"
        
        if not DataValidator.is_valid_port(packet_data['dst_port']):
            return False, f"Invalid destination port: {packet_data['dst_port']}"
        
        # Validate protocol
        if not DataValidator.is_valid_protocol(packet_data['protocol']):
            return False, f"Invalid protocol: {packet_data['protocol']}"
        
        # Validate packet size
        try:
            size = int(packet_data['packet_size'])
            if size < 0:
                return False, "Packet size cannot be negative"
        except (ValueError, TypeError):
            return False, "Invalid packet size"
        
        return True, ""
    
    @staticmethod
    def sanitize_input(user_input: str, max_length: int = 500) -> str:
        """
        Sanitize user input to prevent injection attacks
        
        Args:
            user_input: User input string
            max_length: Maximum allowed length
            
        Returns:
            Sanitized string
        """
        # Remove special characters that could be used in SQL injection
        sanitized = re.sub(r"[';\"\\]", "", user_input)
        # Limit length
        return sanitized[:max_length].strip()


class PortScanner:
    """Detects port scanning patterns"""
    
    @staticmethod
    def detect_port_scan(src_ip: str, port_attempts: List[int], 
                        threshold: int = 10) -> bool:
        """
        Detect if traffic pattern matches port scanning
        
        Args:
            src_ip: Source IP
            port_attempts: List of ports attempted
            threshold: Minimum number of different ports to consider as scan
            
        Returns:
            True if port scan detected, False otherwise
        """
        unique_ports = len(set(port_attempts))
        return unique_ports >= threshold


class ProtocolAnalyzer:
    """Analyzes protocol patterns"""
    
    @staticmethod
    def is_suspicious_protocol_combination(src_ip: str, dst_ip: str, 
                                          protocol: str, port: int) -> bool:
        """
        Check if protocol/port combination is suspicious
        
        Args:
            src_ip: Source IP
            dst_ip: Destination IP
            protocol: Protocol (TCP, UDP, etc.)
            port: Port number
            
        Returns:
            True if suspicious, False otherwise
        """
        # Common suspicious patterns
        suspicious_patterns = {
            'TCP': [23, 21, 25, 53, 69, 135, 139, 445, 1433, 3306, 3389, 27017],  # Telnet, FTP, SMTP, DNS, TFTP, RPC, NetBIOS, SMB, SQL, MySQL, RDP, MongoDB
        }
        
        if protocol.upper() in suspicious_patterns:
            return port in suspicious_patterns[protocol.upper()]
        
        return False


class AnomalyDetector:
    """Detects anomalous network behavior"""
    
    @staticmethod
    def is_high_packet_rate(packets_per_second: float, threshold: float = 1000.0) -> bool:
        """
        Detect unusually high packet rate (possible DoS)
        
        Args:
            packets_per_second: Packet rate
            threshold: Threshold for anomaly
            
        Returns:
            True if anomalous, False otherwise
        """
        return packets_per_second > threshold
    
    @staticmethod
    def is_large_packet_size(packet_size: int, threshold: int = 65535) -> bool:
        """
        Detect unusually large packets
        
        Args:
            packet_size: Packet size in bytes
            threshold: Maximum normal size
            
        Returns:
            True if anomalous, False otherwise
        """
        return packet_size > threshold
    
    @staticmethod
    def is_rapid_connections(connection_count: int, time_window_sec: int = 60,
                            threshold: int = 100) -> bool:
        """
        Detect rapid connection attempts
        
        Args:
            connection_count: Number of connections
            time_window_sec: Time window in seconds
            threshold: Threshold for anomaly
            
        Returns:
            True if anomalous, False otherwise
        """
        connections_per_sec = connection_count / time_window_sec
        return connections_per_sec > (threshold / time_window_sec)
