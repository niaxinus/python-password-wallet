"""Database module for password wallet."""

import sqlite3
import os
from typing import Optional, List, Tuple


DB_PATH = "password_wallet.db"


def init_database() -> None:
    """Initialize SQLite database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create config table for master password hash and salt
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    
    # Create accounts table for storing encrypted passwords
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT NOT NULL,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


def set_master_password(password_hash: str, salt: str) -> None:
    """Store master password hash and salt."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM config WHERE key IN ('password_hash', 'password_salt')")
    cursor.execute("INSERT INTO config (key, value) VALUES (?, ?)", ("password_hash", password_hash))
    cursor.execute("INSERT INTO config (key, value) VALUES (?, ?)", ("password_salt", salt))
    
    conn.commit()
    conn.close()


def get_master_password_hash() -> Optional[Tuple[str, str]]:
    """Retrieve master password hash and salt. Returns (hash, salt) or None."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT value FROM config WHERE key = 'password_hash'")
    hash_row = cursor.fetchone()
    
    cursor.execute("SELECT value FROM config WHERE key = 'password_salt'")
    salt_row = cursor.fetchone()
    
    conn.close()
    
    if hash_row and salt_row:
        return (hash_row[0], salt_row[0])
    return None


def add_password(service: str, username: str, encrypted_password: str) -> None:
    """Add encrypted password to database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO accounts (service, username, password) VALUES (?, ?, ?)",
        (service, username, encrypted_password)
    )
    
    conn.commit()
    conn.close()


def get_passwords() -> List[Tuple[int, str, str]]:
    """Retrieve all accounts. Returns list of (id, service, username)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, service, username FROM accounts ORDER BY service")
    rows = cursor.fetchall()
    
    conn.close()
    return rows


def get_password(account_id: int) -> Optional[Tuple[str, str, str]]:
    """Retrieve encrypted password for account. Returns (service, username, encrypted_password)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT service, username, password FROM accounts WHERE id = ?", (account_id,))
    row = cursor.fetchone()
    
    conn.close()
    return row


def delete_password(account_id: int) -> None:
    """Delete password account from database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM accounts WHERE id = ?", (account_id,))
    
    conn.commit()
    conn.close()


def database_exists() -> bool:
    """Check if database file exists."""
    return os.path.exists(DB_PATH)
