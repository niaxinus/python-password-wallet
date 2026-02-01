# Quick Start Guide

## Installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Application

```bash
source venv/bin/activate
python3 main.py
```

## Running Tests

```bash
source venv/bin/activate
python3 test_app.py
```

## First Time Setup

1. Launch `python3 main.py`
2. You'll see "Set Master Password" screen
3. Enter a strong password (minimum 6 characters)
4. Confirm the password
5. Click "Set Password"
6. You're logged in! Click "Add Password" to start storing passwords

## Features Overview

### Main Dashboard
- **Add Password**: Add new service/password entry
- **View**: Show encrypted password (click eye icon or View button)
- **Copy**: Copy password to clipboard
- **Delete**: Remove password entry
- **Logout**: Exit and return to login screen

## Security

✅ All passwords are encrypted with Fernet (symmetric encryption with authentication)
✅ Master password uses PBKDF2 with 480,000 iterations
✅ No plain text storage
✅ Passwords only decrypted on-demand

## File Structure

```
04-python-password-wallet/
├── main.py              # Entry point
├── ui.py                # GUI implementation
├── crypto.py            # Encryption/decryption
├── db.py                # Database operations
├── test_app.py          # Test suite
├── requirements.txt     # Python dependencies
├── README.md            # Full documentation
├── .gitignore           # Git ignore rules
└── password_wallet.db   # Database (created on first run)
```

## Support

See README.md for detailed documentation and security information.
