import base64
import hashlib
from typing import Optional
from cryptography.fernet import Fernet
from app.config import settings

def _get_cipher() -> Fernet:
    """
    Derives a 256-bit Fernet key from the application SECRET_KEY.
    Ensures deterministic, zero-configuration key management for credential encryption.
    """
    secret = settings.SECRET_KEY or "phishguard_ai_default_encryption_secret_key_2026"
    derived = base64.urlsafe_b64encode(hashlib.sha256(secret.encode("utf-8")).digest())
    return Fernet(derived)

def encrypt_key(plain_key: Optional[str]) -> Optional[str]:
    """
    Encrypts a plaintext API key. Returns None if input is empty or None.
    If input is already encrypted, returns it as-is.
    """
    if not plain_key or not plain_key.strip():
        return None
    plain = plain_key.strip()
    # Check if already a Fernet token
    if plain.startswith("gAAAAA") and len(plain) > 50:
        try:
            _get_cipher().decrypt(plain.encode("utf-8"))
            return plain  # Already valid ciphertext
        except Exception:
            pass
    cipher = _get_cipher()
    encrypted = cipher.encrypt(plain.encode("utf-8")).decode("utf-8")
    return encrypted

def decrypt_key(encrypted_key: Optional[str]) -> Optional[str]:
    """
    Decrypts an encrypted API key. Returns None if input is empty.
    If decryption fails or input is legacy plaintext, returns the original input gracefully.
    """
    if not encrypted_key or not encrypted_key.strip():
        return None
    token = encrypted_key.strip()
    if token.startswith("gAAAAA") and len(token) > 50:
        try:
            cipher = _get_cipher()
            decrypted = cipher.decrypt(token.encode("utf-8")).decode("utf-8")
            return decrypted
        except Exception:
            # If decryption fails (e.g. key changed), fall back to returning None
            return None
    # Legacy plaintext backward compatibility
    return token

def mask_key(raw_or_encrypted_key: Optional[str]) -> str:
    """
    Generates a secure masked representation of an API key for frontend display.
    Never exposes the actual secret bytes.
    Examples:
      'sk-proj-1234567890abcdef' -> 'sk-proj-••••••••••••cdef'
      'AIzaSyB1234567890'       -> 'AIza••••••••7890'
      None / empty               -> 'Not Configured'
    """
    if not raw_or_encrypted_key or not str(raw_or_encrypted_key).strip():
        return "Not Configured"

    decrypted = decrypt_key(raw_or_encrypted_key)
    if not decrypted or not decrypted.strip():
        return "Not Configured"

    k = decrypted.strip()
    length = len(k)

    if length <= 8:
        return "••••••••"

    # Identify common prefixes
    prefix = ""
    for known_pfx in ["sk-proj-", "sk-ant-", "sk-", "gsk_", "AIzaSy", "hf_"]:
        if k.startswith(known_pfx):
            prefix = known_pfx
            break

    if prefix and len(prefix) < length - 4:
        suffix = k[-4:]
        mask_len = min(16, max(8, length - len(prefix) - 4))
        return f"{prefix}{'•' * mask_len}{suffix}"

    # Default mask showing first 4 and last 4 chars
    prefix = k[:4]
    suffix = k[-4:]
    return f"{prefix}{'•' * 12}{suffix}"
