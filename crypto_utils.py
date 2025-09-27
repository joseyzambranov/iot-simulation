#!/usr/bin/env python3
"""
Cryptographic utilities for IoT device simulation
Provides encryption/decryption and key generation functions
"""

import secrets
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64


def generate_api_key(length: int = 64) -> str:
    """Generate a secure random API key"""
    return secrets.token_hex(length // 2)  # hex gives 2 chars per byte


def generate_device_id() -> str:
    """Generate a unique device ID"""
    return f"device_{secrets.token_hex(8)}"


def hash_data(data: str) -> str:
    """Create SHA-256 hash of data"""
    return hashlib.sha256(data.encode()).hexdigest()


def encrypt_payload(payload: str, key: str) -> str:
    """Encrypt payload using Fernet symmetric encryption"""
    try:
        # Derive key from string
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'iot_security_salt',
            iterations=100000,
        )

        derived_key = base64.urlsafe_b64encode(kdf.derive(key.encode()))
        f = Fernet(derived_key)

        encrypted = f.encrypt(payload.encode())
        return base64.urlsafe_b64encode(encrypted).decode()

    except Exception as e:
        raise Exception(f"Encryption failed: {str(e)}")


def decrypt_payload(encrypted_payload: str, key: str) -> str:
    """Decrypt payload using Fernet symmetric encryption"""
    try:
        # Derive key from string
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'iot_security_salt',
            iterations=100000,
        )

        derived_key = base64.urlsafe_b64encode(kdf.derive(key.encode()))
        f = Fernet(derived_key)

        encrypted_data = base64.urlsafe_b64decode(encrypted_payload.encode())
        decrypted = f.decrypt(encrypted_data)
        return decrypted.decode()

    except Exception as e:
        raise Exception(f"Decryption failed: {str(e)}")


def create_secure_payload(device_id: str, data: dict, api_key: str) -> dict:
    """Create a secure payload with integrity checking"""
    import json
    import time

    # Add timestamp and device info
    payload = {
        'device_id': device_id,
        'timestamp': int(time.time()),
        'data': data
    }

    # Convert to JSON
    json_payload = json.dumps(payload, sort_keys=True)

    # Create hash for integrity
    payload_hash = hash_data(json_payload + api_key)

    # Create final secure payload
    secure_payload = {
        'payload': json_payload,
        'hash': payload_hash,
        'version': '1.0'
    }

    return secure_payload


def verify_secure_payload(secure_payload: dict, api_key: str) -> bool:
    """Verify the integrity of a secure payload"""
    try:
        payload = secure_payload.get('payload')
        received_hash = secure_payload.get('hash')

        if not payload or not received_hash:
            return False

        # Recalculate hash
        calculated_hash = hash_data(payload + api_key)

        # Compare hashes
        return calculated_hash == received_hash

    except Exception:
        return False