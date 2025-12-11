"""Encryption utilities for sensitive data"""
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os
from flask import current_app

def get_cipher_suite():
    """Get or create the cipher suite for encryption/decryption"""
    key = current_app.config.get('ENCRYPTION_KEY', 'dev-encryption-key-32-bytes-long!')
    
    # Ensure key is exactly 32 bytes
    if isinstance(key, str):
        key = key.encode()
    if len(key) < 32:
        key = key + b'\x00' * (32 - len(key))
    else:
        key = key[:32]
    
    # Derive a valid Fernet key from the encryption key
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b'anniversary_salt',
        iterations=100000
    )
    derived_key = base64.urlsafe_b64encode(kdf.derive(key))
    
    return Fernet(derived_key)

def encrypt_data(data):
    """Encrypt data and return base64 encoded string"""
    if isinstance(data, str):
        data = data.encode()
    
    cipher_suite = get_cipher_suite()
    encrypted_data = cipher_suite.encrypt(data)
    
    return encrypted_data.decode('utf-8')

def decrypt_data(encrypted_data):
    """Decrypt base64 encoded encrypted data"""
    if isinstance(encrypted_data, str):
        encrypted_data = encrypted_data.encode()
    
    cipher_suite = get_cipher_suite()
    decrypted_data = cipher_suite.decrypt(encrypted_data)
    
    return decrypted_data.decode('utf-8')

def encrypt_qr_data(cws_id, email, reporting_manager):
    """Encrypt QR code data containing user information"""
    data = f"{cws_id}|{email}|{reporting_manager}"
    return encrypt_data(data)

def decrypt_qr_data(encrypted_data):
    """Decrypt QR code data and return tuple of (cws_id, email, reporting_manager)"""
    try:
        data = decrypt_data(encrypted_data)
        parts = data.split('|')
        if len(parts) == 3:
            return tuple(parts)
    except:
        pass
    return None
