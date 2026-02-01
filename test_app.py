#!/usr/bin/env python3
"""Integration tests for Password Wallet application."""

import os
import sys
import tempfile
import sqlite3
from crypto import (
    hash_master_password, verify_master_password,
    derive_key_from_password, encrypt_password, decrypt_password
)
from db import init_database, set_master_password, get_master_password_hash
from db import add_password, get_passwords, get_password, delete_password


def test_password_hashing():
    """Test master password hashing and verification."""
    print("Testing password hashing...")
    
    password = "MySecurePassword123"
    hash_hex, salt_hex = hash_master_password(password)
    
    assert verify_master_password(password, hash_hex, salt_hex), "Password verification failed"
    assert not verify_master_password("WrongPassword", hash_hex, salt_hex), "Wrong password should fail"
    
    print("✓ Password hashing and verification working")


def test_key_derivation():
    """Test encryption key derivation."""
    print("Testing key derivation...")
    
    password = "MySecurePassword123"
    salt = b"test_salt_1234567890123456789012"
    
    key1 = derive_key_from_password(password, salt)
    key2 = derive_key_from_password(password, salt)
    
    assert key1 == key2, "Same password should derive same key"
    assert isinstance(key1, bytes), "Key should be bytes"
    
    print("✓ Key derivation working")


def test_encryption_decryption():
    """Test password encryption and decryption."""
    print("Testing encryption/decryption...")
    
    password = "MySecurePassword123"
    salt = b"test_salt_1234567890123456789012"
    key = derive_key_from_password(password, salt)
    
    test_passwords = [
        "SimplePassword",
        "P@ssw0rd!WithSymbols",
        "VeryLongPasswordWith123AndSymbols!@#$%^&*()",
        "🔐SecureWithEmoji"
    ]
    
    for test_pwd in test_passwords:
        encrypted = encrypt_password(test_pwd, key)
        decrypted = decrypt_password(encrypted, key)
        assert decrypted == test_pwd, f"Password mismatch: {test_pwd}"
    
    print("✓ Encryption/decryption working")


def test_database_operations():
    """Test SQLite database operations."""
    print("Testing database operations...")
    
    # Use temporary database
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
        db_path = f.name
    
    try:
        import db as db_module
        original_db_path = db_module.DB_PATH
        db_module.DB_PATH = db_path
        
        # Initialize database
        init_database()
        
        # Test master password storage
        hash_hex, salt_hex = hash_master_password("TestPassword123")
        set_master_password(hash_hex, salt_hex)
        
        stored = get_master_password_hash()
        assert stored == (hash_hex, salt_hex), "Master password not stored correctly"
        
        # Test password storage
        password = "MySecurePassword123"
        salt = b"test_salt_1234567890123456789012"
        key = derive_key_from_password(password, salt)
        
        encrypted = encrypt_password("gmail_password_123", key)
        add_password("Gmail", "user@gmail.com", encrypted)
        
        passwords = get_passwords()
        assert len(passwords) == 1, "Password not added"
        assert passwords[0][1] == "Gmail", "Service name incorrect"
        
        # Test password retrieval
        account_id = passwords[0][0]
        service, username, enc_pwd = get_password(account_id)
        assert service == "Gmail", "Service retrieval failed"
        decrypted = decrypt_password(enc_pwd, key)
        assert decrypted == "gmail_password_123", "Password decryption failed"
        
        # Test deletion
        delete_password(account_id)
        passwords = get_passwords()
        assert len(passwords) == 0, "Password not deleted"
        
        print("✓ Database operations working")
        
    finally:
        db_module.DB_PATH = original_db_path
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_security_properties():
    """Test security properties."""
    print("Testing security properties...")
    
    password = "MySecurePassword123"
    hash1, salt1 = hash_master_password(password)
    hash2, salt2 = hash_master_password(password)
    
    # Different salts should produce different hashes
    assert hash1 != hash2, "Different salts should produce different hashes"
    
    # Verify both work
    assert verify_master_password(password, hash1, salt1), "First hash should verify"
    assert verify_master_password(password, hash2, salt2), "Second hash should verify"
    
    # Encryption with same key produces different ciphertexts (due to Fernet's timestamp)
    salt = b"test_salt_1234567890123456789012"
    key = derive_key_from_password(password, salt)
    
    plaintext = "TestPassword123"
    encrypted1 = encrypt_password(plaintext, key)
    encrypted2 = encrypt_password(plaintext, key)
    
    # Both should decrypt to same value
    assert decrypt_password(encrypted1, key) == plaintext, "First encryption failed"
    assert decrypt_password(encrypted2, key) == plaintext, "Second encryption failed"
    
    print("✓ Security properties validated")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Password Wallet - Integration Tests")
    print("=" * 60)
    print()
    
    try:
        test_password_hashing()
        test_key_derivation()
        test_encryption_decryption()
        test_database_operations()
        test_security_properties()
        
        print()
        print("=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        return 0
    except AssertionError as e:
        print()
        print("=" * 60)
        print(f"❌ Test failed: {e}")
        print("=" * 60)
        return 1
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Unexpected error: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
