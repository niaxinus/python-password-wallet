"""Encryption module using Fernet (symmetric encryption)."""

import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import hashlib


def hash_master_password(password: str, salt: bytes = None) -> tuple[str, str]:
    """Hash master password for verification. Returns (hash, salt)."""
    if salt is None:
        salt = os.urandom(32)
    
    hash_obj = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000,
        dklen=32
    )
    
    hash_hex = hash_obj.hex()
    salt_hex = salt.hex()
    return hash_hex, salt_hex


def verify_master_password(password: str, stored_hash: str, salt_hex: str) -> bool:
    """Verify master password against stored hash."""
    salt = bytes.fromhex(salt_hex)
    new_hash, _ = hash_master_password(password, salt)
    return new_hash == stored_hash


def derive_key_from_password(password: str, salt: bytes) -> bytes:
    """Derive encryption key from master password using PBKDF2."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
        backend=default_backend()
    )
    key = kdf.derive(password.encode('utf-8'))
    return base64.urlsafe_b64encode(key)


def encrypt_password(password: str, key: bytes) -> str:
    """Encrypt a password. Returns encrypted string."""
    cipher = Fernet(key)
    encrypted = cipher.encrypt(password.encode('utf-8'))
    return encrypted.decode('utf-8')


def decrypt_password(encrypted_password: str, key: bytes) -> str:
    """Decrypt a password. Returns plain text password."""
    cipher = Fernet(key)
    decrypted = cipher.decrypt(encrypted_password.encode('utf-8'))
    return decrypted.decode('utf-8')
