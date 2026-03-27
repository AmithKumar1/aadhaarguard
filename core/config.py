"""
Configuration management with AES-256 encryption.

Uses Fernet (symmetric encryption) with key derived from:
- User's system UUID (hardware binding)
- User's PIN (secret component)

Aadhaar number is stored as one-way SHA-256 hash only.
"""

import hashlib
import json
import os
import uuid
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import base64


CONFIG_DIR = Path.home() / ".aadhaarguard"
CONFIG_FILE = CONFIG_DIR / "config.enc"
KEY_FILE = CONFIG_DIR / "key.key"


def get_system_uuid() -> str:
    """Get unique hardware identifier for this machine."""
    return str(uuid.getnode())


def derive_key(pin: str, salt: bytes) -> bytes:
    """Derive encryption key from PIN + system UUID using PBKDF2."""
    system_uuid = get_system_uuid().encode()
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
        backend=default_backend(),
    )
    # Combine PIN with system UUID for hardware-bound encryption
    password = f"{pin}:{system_uuid.decode()}".encode()
    key = kdf.derive(password)
    return base64.urlsafe_b64encode(key)


class Config:
    """Encrypted configuration storage."""

    def __init__(self):
        self.aadhaar_hash: Optional[str] = None
        self.aadhaar_number: Optional[str] = None  # In-memory only
        self.phone: str = ""
        self.pin: Optional[str] = None
        self.check_interval_minutes: int = 30
        self.telegram_enabled: bool = False
        self.telegram_bot_token: str = ""
        self.telegram_chat_id: str = ""
        self.whatsapp_enabled: bool = False
        self.whatsapp_phone: str = ""  # Phone to send alerts to
        self.email_enabled: bool = False
        self.email_smtp_server: str = "smtp.gmail.com"
        self.email_smtp_port: int = 587
        self.email_username: str = ""
        self.email_password: str = ""
        self.email_recipient: str = ""
        self.desktop_enabled: bool = True
        self.uidai_enabled: bool = True
        self.it_portal_enabled: bool = False
        self.pan_number: Optional[str] = None

    def _ensure_config_dir(self):
        """Create config directory if it doesn't exist."""
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    def save(self, pin: str):
        """
        Save configuration to encrypted file.

        Args:
            pin: User's PIN for encryption key derivation
        """
        self._ensure_config_dir()

        # Generate salt if first time
        if not KEY_FILE.exists():
            salt = os.urandom(16)
            KEY_FILE.write_bytes(salt)
        else:
            salt = KEY_FILE.read_bytes()

        # Derive key
        key = derive_key(pin, salt)
        fernet = Fernet(key)

        # Prepare config data (exclude plaintext Aadhaar)
        data = {
            "aadhaar_hash": self.aadhaar_hash,
            "phone": self.phone,
            "check_interval_minutes": self.check_interval_minutes,
            "telegram_enabled": self.telegram_enabled,
            "telegram_bot_token": self.telegram_bot_token,
            "telegram_chat_id": self.telegram_chat_id,
            "whatsapp_enabled": self.whatsapp_enabled,
            "whatsapp_phone": self.whatsapp_phone,
            "email_enabled": self.email_enabled,
            "email_smtp_server": self.email_smtp_server,
            "email_smtp_port": self.email_smtp_port,
            "email_username": self.email_username,
            "email_password": self.email_password,
            "email_recipient": self.email_recipient,
            "desktop_enabled": self.desktop_enabled,
            "uidai_enabled": self.uidai_enabled,
            "it_portal_enabled": self.it_portal_enabled,
            "pan_number": self._hash_pan() if self.pan_number else None,
        }

        # Encrypt and save
        encrypted = fernet.encrypt(json.dumps(data).encode())
        CONFIG_FILE.write_bytes(encrypted)

    def load(self, pin: str) -> bool:
        """
        Load configuration from encrypted file.

        Args:
            pin: User's PIN for decryption

        Returns:
            True if successful, False otherwise
        """
        if not CONFIG_FILE.exists() or not KEY_FILE.exists():
            return False

        try:
            salt = KEY_FILE.read_bytes()
            key = derive_key(pin, salt)
            fernet = Fernet(key)

            encrypted = CONFIG_FILE.read_bytes()
            decrypted = fernet.decrypt(encrypted)
            data = json.loads(decrypted)

            self.aadhaar_hash = data.get("aadhaar_hash")
            self.phone = data.get("phone", "")
            self.check_interval_minutes = data.get("check_interval_minutes", 30)
            self.telegram_enabled = data.get("telegram_enabled", False)
            self.telegram_bot_token = data.get("telegram_bot_token", "")
            self.telegram_chat_id = data.get("telegram_chat_id", "")
            self.whatsapp_enabled = data.get("whatsapp_enabled", False)
            self.whatsapp_phone = data.get("whatsapp_phone", "")
            self.email_enabled = data.get("email_enabled", False)
            self.email_smtp_server = data.get("email_smtp_server", "smtp.gmail.com")
            self.email_smtp_port = data.get("email_smtp_port", 587)
            self.email_username = data.get("email_username", "")
            self.email_password = data.get("email_password", "")
            self.email_recipient = data.get("email_recipient", "")
            self.desktop_enabled = data.get("desktop_enabled", True)
            self.uidai_enabled = data.get("uidai_enabled", True)
            self.it_portal_enabled = data.get("it_portal_enabled", False)
            self.pan_number = data.get("pan_number")  # Already hashed

            return True
        except Exception:
            return False

    def set_aadhaar(self, aadhaar_number: str):
        """Store Aadhaar number (hash only in config, plaintext in memory)."""
        self.aadhaar_number = aadhaar_number  # In-memory only
        self.aadhaar_hash = self._hash_aadhaar(aadhaar_number)

    def _hash_aadhaar(self, aadhaar_number: str) -> str:
        """Create one-way SHA-256 hash of Aadhaar number."""
        return hashlib.sha256(aadhaar_number.encode()).hexdigest()

    def _hash_pan(self) -> str:
        """Create one-way SHA-256 hash of PAN number."""
        if not self.pan_number:
            return ""
        return hashlib.sha256(self.pan_number.encode()).hexdigest()

    def verify_aadhaar_hash(self, aadhaar_number: str) -> bool:
        """Verify if provided Aadhaar matches stored hash."""
        return self._hash_aadhaar(aadhaar_number) == self.aadhaar_hash

    def exists(self) -> bool:
        """Check if config file exists."""
        return CONFIG_FILE.exists() and KEY_FILE.exists()
