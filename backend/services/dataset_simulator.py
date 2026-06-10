"""
Dataset Simulation Service
Generates simulated traffic data from datasets for testing
"""
import logging
import csv
import random
from typing import Dict, List, Optional
from datetime import datetime
import threading
import time
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)


class DatasetSimulator:
    """Generates simulated network traffic from dataset files"""
    
    def __init__(self, dataset_path: Optional[str] = None):
        """
        Initialize dataset simulator
        
        Args:
            dataset_path: Path to dataset CSV file
        """
        self.dataset_path = dataset_path
        self.packets = []
        self.current_index = 0
        self.is_running = False
        self.thread = None
        self.generation_rate = 10  # packets per second
        self.callbacks = []
        self.packet_count = 0
        
        # Load default dataset if available
        if self.dataset_path is None:
            self.dataset_path = self._find_dataset()
        
        if self.dataset_path:
            self._load_dataset()
        else:
            logger.warning("No dataset found. Using minimal simulated data.")
            self._create_minimal_dataset()
    
    def _find_dataset(self) -> Optional[str]:
        """Find available dataset file"""
        search_paths = [
            Path('CNS-main/dataset/example_full_features_balanced.csv'),
            Path('CNS-main/dataset/example_full_features.csv'),
            Path('dataset/example_full_features_balanced.csv'),
            Path('dataset/example_full_features.csv'),
        ]
        
        for path in search_paths:
            if path.exists():
                logger.info(f"✓ Found dataset: {path}")
                return str(path)
        
        return None
    
    def _load_dataset(self):
        """Load packets from dataset CSV"""
        try:
            if not self.dataset_path or not Path(self.dataset_path).exists():
                logger.warning(f"Dataset not found: {self.dataset_path}")
                self._create_minimal_dataset()
                return
            
            df = pd.read_csv(self.dataset_path)
            
            # Expected columns from standard network IDS datasets
            for idx, row in df.iterrows():
                packet = self._row_to_packet(row)
                if packet:
                    self.packets.append(packet)
            
            logger.info(f"✓ Loaded {len(self.packets)} packets from dataset")
            
            if len(self.packets) == 0:
                self._create_minimal_dataset()
        
        except Exception as e:
            logger.error(f"Error loading dataset: {str(e)}")
            self._create_minimal_dataset()
    
    def _row_to_packet(self, row) -> Optional[Dict]:
        """Convert CSV row to packet dictionary"""
        try:
            # Handle different column name variations
            row_dict = row.to_dict() if hasattr(row, 'to_dict') else dict(row)
            
            # Extract or generate packet data
            packet = {
                'src_ip': str(row_dict.get('Source IP', self._random_ip())),
                'dst_ip': str(row_dict.get('Destination IP', self._random_ip())),
                'src_port': int(row_dict.get('Source Port', random.randint(1024, 65535))),
                'dst_port': int(row_dict.get('Destination Port', random.randint(1, 1024))),
                'protocol': str(row_dict.get('Protocol', random.choice(['TCP', 'UDP', 'ICMP']))),
                'packet_size': int(row_dict.get('Total Length', random.randint(40, 1500))),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # Copy all other columns from the original dataset row
            for k, v in row_dict.items():
                if k not in packet:
                    packet[k] = v
            
            # Add label if available
            if 'Label' in row_dict:
                packet['label'] = str(row_dict['Label']).upper()
            elif 'label' in row_dict:
                packet['label'] = str(row_dict['label']).upper()
            
            return packet
        
        except Exception as e:
            logger.debug(f"Error converting row: {str(e)}")
            return None
    
    def _create_minimal_dataset(self):
        """Create minimal simulated dataset"""
        self.packets = [
            {
                'src_ip': '192.168.1.100',
                'dst_ip': '8.8.8.8',
                'src_port': 54321,
                'dst_port': 443,
                'protocol': 'TCP',
                'packet_size': 512,
                'timestamp': datetime.utcnow().isoformat(),
                'label': 'BENIGN'
            },
            {
                'src_ip': '192.168.1.101',
                'dst_ip': '192.168.1.1',
                'src_port': 12345,
                'dst_port': 22,
                'protocol': 'TCP',
                'packet_size': 256,
                'timestamp': datetime.utcnow().isoformat(),
                'label': 'BENIGN'
            },
            {
                'src_ip': '10.0.0.50',
                'dst_ip': '192.168.1.1',
                'src_port': 65432,
                'dst_port': 443,
                'protocol': 'TCP',
                'packet_size': 1024,
                'timestamp': datetime.utcnow().isoformat(),
                'label': 'MALICIOUS'
            },
            {
                'src_ip': '172.16.0.1',
                'dst_ip': '8.8.4.4',
                'src_port': 53,
                'dst_port': 53,
                'protocol': 'UDP',
                'packet_size': 128,
                'timestamp': datetime.utcnow().isoformat(),
                'label': 'BENIGN'
            }
        ]
        logger.info(f"✓ Created {len(self.packets)} minimal simulated packets")
    
    @staticmethod
    def _random_ip() -> str:
        """Generate random IP address"""
        return '.'.join(str(random.randint(1, 254)) for _ in range(4))
    
    def start(self):
        """Start simulated traffic generation"""
        if self.is_running:
            logger.warning("Simulator already running")
            return
        
        self.is_running = True
        self.current_index = 0
        self.thread = threading.Thread(target=self._generation_loop, daemon=True)
        self.thread.start()
        logger.info("✓ Dataset simulator started")
    
    def stop(self):
        """Stop simulated traffic generation"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("✓ Dataset simulator stopped")
    
    def _generation_loop(self):
        """Main simulation loop"""
        while self.is_running:
            if self.packets:
                # Get next packet (cycle through dataset)
                packet = self.packets[self.current_index % len(self.packets)]
                self.current_index += 1
                self.packet_count += 1
                
                # Add some randomization
                packet_copy = packet.copy()
                packet_copy['src_port'] = random.randint(1024, 65535)
                packet_copy['packet_size'] = random.randint(40, 1500)
                packet_copy['timestamp'] = datetime.utcnow().isoformat()
                
                # Call registered callbacks
                for callback in self.callbacks:
                    try:
                        callback(packet_copy)
                    except Exception as e:
                        logger.error(f"Callback error: {str(e)}")
                
                # Control generation rate
                time.sleep(1.0 / self.generation_rate)
            else:
                time.sleep(0.1)
    
    def register_callback(self, callback):
        """Register callback for generated packets"""
        self.callbacks.append(callback)
    
    def set_generation_rate(self, rate: int):
        """Set packet generation rate (packets per second)"""
        if 1 <= rate <= 1000:
            self.generation_rate = rate
            logger.info(f"✓ Generation rate set to {rate} packets/second")
        else:
            logger.error(f"Invalid generation rate: {rate}")
    
    def get_next_packet(self) -> Optional[Dict]:
        """Get next packet without callbacks"""
        if not self.packets:
            return None
        
        packet = self.packets[self.current_index % len(self.packets)]
        self.current_index += 1
        self.packet_count += 1
        
        packet_copy = packet.copy()
        packet_copy['src_port'] = random.randint(1024, 65535)
        packet_copy['packet_size'] = random.randint(40, 1500)
        packet_copy['timestamp'] = datetime.utcnow().isoformat()
        
        return packet_copy
    
    def get_stats(self) -> Dict:
        """Get simulator statistics"""
        return {
            'total_packets_in_dataset': len(self.packets),
            'packets_generated': self.packet_count,
            'current_generation_rate': self.generation_rate,
            'is_running': self.is_running
        }


# Singleton instance
_simulator = None


def get_dataset_simulator(dataset_path: Optional[str] = None) -> DatasetSimulator:
    """Get dataset simulator instance"""
    global _simulator
    if _simulator is None:
        _simulator = DatasetSimulator(dataset_path)
    return _simulator
