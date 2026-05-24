"""
AES Encryption Utility Module
Handles encryption and decryption of sensitive data (logs, IPs, attack types)
"""
import os
import json
import hashlib
from cryptography.fernet import Fernet
import base64
from typing import Union, Dict, Any


class EncryptionManager:
    """Manages AES encryption and decryption operations"""
    
    def __init__(self, encryption_key: str = None):
        """
        Initialize encryption manager
        
        Args:
            encryption_key: Base encryption key (will be derived with PBKDF2)
        """
        self.encryption_key = encryption_key or os.environ.get('ENCRYPTION_KEY', 'change-this-32-char-key!!!!!')
        self.salt = b'cns-ids-system-salt'  # Should be random in production
        self.cipher_suite = self._initialize_cipher()
    
    def _initialize_cipher(self) -> Fernet:
        """
        Initialize Fernet cipher with SHA256 derived key
        
        Returns:
            Fernet cipher suite
        """
        # Derive a key from the encryption key using SHA256
        # Simple key derivation: hash the key with salt 100k times
        derived = self.encryption_key.encode() + self.salt
        for _ in range(100000):
            derived = hashlib.sha256(derived).digest()
        
        # Fernet requires a URL-safe base64 encoded 32-byte key
        derived_key = base64.urlsafe_b64encode(derived[:32])
        return Fernet(derived_key)
    
    def encrypt(self, data: Union[str, Dict, Any]) -> str:
        """
        Encrypt data (string, dict, or any JSON-serializable object)
        
        Args:
            data: Data to encrypt
            
        Returns:
            Encrypted string (base64 encoded)
        """
        try:
            # Convert dict/objects to JSON string
            if isinstance(data, dict) or not isinstance(data, str):
                plaintext = json.dumps(data)
            else:
                plaintext = data
            
            # Encrypt
            encrypted = self.cipher_suite.encrypt(plaintext.encode())
            return base64.urlsafe_b64encode(encrypted).decode('utf-8')
        except Exception as e:
            raise ValueError(f"Encryption failed: {str(e)}")
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt data and return as string
        
        Args:
            encrypted_data: Encrypted string (base64 encoded)
            
        Returns:
            Decrypted plaintext string
        """
        try:
            encrypted = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted = self.cipher_suite.decrypt(encrypted)
            return decrypted.decode('utf-8')
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")
    
    def decrypt_to_dict(self, encrypted_data: str) -> Dict:
        """
        Decrypt data and parse as JSON
        
        Args:
            encrypted_data: Encrypted JSON string
            
        Returns:
            Decrypted dictionary
        """
        plaintext = self.decrypt(encrypted_data)
        return json.loads(plaintext)
    
    def encrypt_dict(self, data: Dict) -> str:
        """
        Encrypt a dictionary
        
        Args:
            data: Dictionary to encrypt
            
        Returns:
            Encrypted string
        """
        return self.encrypt(data)
    
    @staticmethod
    def hash_ip(ip: str) -> str:
        """
        Hash an IP address for partial anonymization
        
        Args:
            ip: IP address string
            
        Returns:
            Hashed IP
        """
        import hashlib
        return hashlib.sha256(ip.encode()).hexdigest()[:16]


# Singleton instance
_encryption_manager = None

def get_encryption_manager(key: str = None) -> EncryptionManager:
    """Get or create encryption manager instance"""
    global _encryption_manager
    if _encryption_manager is None:
        _encryption_manager = EncryptionManager(key)
    return _encryption_manager
