import base64
import hashlib
import os

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from app.config import settings


def _key(key_str: str) -> bytes:
    return hashlib.sha256(key_str.encode()).digest()  # always 32 bytes


def encrypt(plaintext: str, key_str: str) -> tuple[str, str]:
    key = _key(key_str)
    iv = os.urandom(16)
    padder = padding.PKCS7(128).padder()
    padded = padder.update(plaintext.encode()) + padder.finalize()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    enc = cipher.encryptor()
    ct = enc.update(padded) + enc.finalize()
    return base64.b64encode(ct).decode(), base64.b64encode(iv).decode()


def decrypt(encrypted_content: str, iv_b64: str, key_str: str) -> str:
    try:
        key = _key(key_str)
        iv = base64.b64decode(iv_b64)
        ct = base64.b64decode(encrypted_content)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        dec = cipher.decryptor()
        padded = dec.update(ct) + dec.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        return (unpadder.update(padded) + unpadder.finalize()).decode()
    except Exception as exc:
        raise ValueError("Decryption failed: invalid ciphertext or key") from exc


def encrypt_note(body: str) -> tuple[str, str]:
    if not settings.ENCRYPTION_KEY:
        raise RuntimeError("ENCRYPTION_KEY is not configured")
    return encrypt(body, settings.ENCRYPTION_KEY)


def decrypt_note(encrypted_content: str, iv: str) -> str:
    if not settings.ENCRYPTION_KEY:
        raise RuntimeError("ENCRYPTION_KEY is not configured")
    return decrypt(encrypted_content, iv, settings.ENCRYPTION_KEY)
