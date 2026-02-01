# Password Wallet

A secure password storage application built with Python, tkinter, and Fernet encryption.

## Features

- 🔐 **Secure Storage**: Passwords encrypted with Fernet (symmetric encryption with authentication)
- 🔑 **Master Password**: Protect your wallet with a master password
- 💾 **SQLite Database**: Lightweight local storage
- 🖥️ **User-Friendly GUI**: Built with tkinter
- 📋 **Copy to Clipboard**: Easy password copying
- 🗑️ **Password Management**: Add, view, and delete stored passwords

## Security

The application uses several security measures:

1. **Fernet Encryption**: Symmetric encryption with authentication (prevents tampering)
2. **PBKDF2 Key Derivation**: Master password converted to encryption key using PBKDF2 (480,000 iterations)
3. **Password Hashing**: Master password verification uses PBKDF2 with SHA-256
4. **No Plain Text Storage**: Passwords are only decrypted when explicitly requested
5. **Local Storage**: All data stored locally in SQLite database

## Installation

1. Clone or download this repository
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python3 main.py
```

### First Time Setup

1. Launch the application
2. Set a strong master password (minimum 6 characters)
3. Confirm the password
4. You're ready to start storing passwords

### Adding a Password

1. Click "Add Password"
2. Enter the service name (e.g., "Gmail", "GitHub")
3. Enter your username/email
4. Enter the password
5. Click "Save"

### Managing Passwords

- **View**: Click "View" to see the password
- **Copy**: Click "Copy" to copy password to clipboard
- **Delete**: Click "Delete" to remove a password entry

### Logout

Click "Logout" to return to the login screen and secure your session.

## File Structure

- `main.py` - Entry point
- `ui.py` - tkinter GUI implementation
- `crypto.py` - Encryption/decryption functions
- `db.py` - SQLite database operations
- `password_wallet.db` - Database file (created on first run)

## Technical Details

### Encryption Flow

1. User enters master password
2. Master password → PBKDF2 hash (480,000 iterations) for verification
3. Master password → PBKDF2-derived key for Fernet encryption
4. Each stored password encrypted with Fernet using the derived key
5. Encrypted passwords stored in SQLite database

### Dependencies

- **cryptography**: Fernet encryption, PBKDF2, secure hashing
- **pyperclip**: Clipboard management (optional for password copying)
- **tkinter**: GUI (built-in with Python)
- **sqlite3**: Database (built-in with Python)

## Limitations & Future Improvements

### Current Limitations

- Single user only (no multi-user support)
- No auto-lock after inactivity
- No backup/export functionality
- No password strength checker
- No master password reset mechanism

### Planned Features

- [ ] Auto-lock after inactivity
- [ ] Password generator
- [ ] Category/folder organization
- [ ] Export/backup functionality
- [ ] Master password reset with recovery code
- [ ] Password strength indicator
- [ ] Search functionality

## Security Warnings

⚠️ **Important**: 

1. This is a personal project for secure local password storage
2. Master password cannot be recovered if forgotten
3. Keep your `password_wallet.db` file safe - it contains your encrypted passwords
4. Don't share your computer while the application is running
5. Close the application to secure your session

## License

MIT License

## Contributing

Feel free to suggest improvements and report issues.
