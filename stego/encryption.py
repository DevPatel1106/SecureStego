# from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
# from cryptography.hazmat.primitives import hashes
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# import os

# from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
# from cryptography.hazmat.primitives import hashes
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# import os

# def encrypt_message(message: bytes | str, password: str):
#     if isinstance(message, str):
#         message = message.encode()

#     salt = os.urandom(16)
#     nonce = os.urandom(12)

#     kdf = PBKDF2HMAC(
#         algorithm=hashes.SHA256(),
#         length=32,
#         salt=salt,
#         iterations=100_000
#     )
#     key = kdf.derive(password.encode())

#     aesgcm = AESGCM(key)
#     ciphertext = aesgcm.encrypt(nonce, message, None)

#     return salt, nonce, ciphertext

# def decrypt_message(salt: bytes, nonce: bytes, ciphertext: bytes, password: str):
#     kdf = PBKDF2HMAC(
#         algorithm=hashes.SHA256(),
#         length=32,
#         salt=salt,
#         iterations=100_000
#     )
#     key = kdf.derive(password.encode())

#     aesgcm = AESGCM(key)
#     decrypted = aesgcm.decrypt(nonce, ciphertext, None)
    
#     # Always decode bytes to string
#     return decrypted.decode()

# # Test
# if __name__ == "__main__":
#     msg = "This is a secret!"
#     pwd = "StrongPassword123"
    
#     salt, nonce, ciphertext = encrypt_message(msg, pwd)
#     print("Encrypted:", ciphertext)
    
#     original = decrypt_message(salt, nonce, ciphertext, pwd)
#     print("Decrypted:", original)


# #Test
# if __name__ == "__main__":
#     msg = "This is a secret!"
#     pwd = "StrongPassword123"
    
#     salt, nonce, ciphertext = encrypt_message(msg, pwd)
#     print("Encrypted:", ciphertext)
    
#     original = decrypt_message(salt, nonce, ciphertext, pwd)
#     print("Decrypted:", original)

from __future__ import annotations

import os
from typing import Union, Optional

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# ---- Constants ----
SALT_LEN = 16           # 128-bit salt
NONCE_LEN = 12          # 96-bit nonce (recommended for AES-GCM)
PBKDF2_ITERS = 100_000  # adjust upward for higher security if performance allows

# ---- Core key derivation ----
def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERS,
    )
    return kdf.derive(password.encode())

# ---- Bytes APIs (recommended for stego) ----
def encrypt_bytes(data: bytes, password: str, aad: Optional[bytes] = None):
    """
    Encrypt arbitrary bytes with password-derived AES-GCM.
    Returns (salt, nonce, ciphertext).
    """
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(nonce, data, aad)
    return salt, nonce, ct

def decrypt_bytes(salt: bytes, nonce: bytes, ciphertext: bytes, password: str, aad: Optional[bytes] = None) -> bytes:
    """
    Decrypt to raw bytes. DO NOT decode here—caller decides whether to decode or treat as binary.
    """
    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext, aad)

# ---- Text convenience APIs (only if you know the payload is UTF-8 text) ----
def encrypt_text(text: str, password: str, aad: Optional[bytes] = None):
    return encrypt_bytes(text.encode("utf-8"), password, aad)

def decrypt_text(salt: bytes, nonce: bytes, ciphertext: bytes, password: str, aad: Optional[bytes] = None) -> str:
    return decrypt_bytes(salt, nonce, ciphertext, password, aad).decode("utf-8")

# ---- Backward-compatible names used in your project ----
# NOTE: These now operate on bytes-in/bytes-out to be safe for image/audio/video stego.
def encrypt_message(message: Union[bytes, str], password: str):
    """
    If given str, it is encoded as UTF-8 first. Returns (salt, nonce, ciphertext).
    """
    if isinstance(message, str):
        message = message.encode("utf-8")
    return encrypt_bytes(message, password)

def decrypt_message(salt: bytes, nonce: bytes, ciphertext: bytes, password: str) -> bytes:
    """
    Returns raw bytes. Caller is responsible for deciding whether to decode or not.
    """
    return decrypt_bytes(salt, nonce, ciphertext, password)


# ---- Self-test ----
if __name__ == "__main__":
    # Text test
    msg = "This is a secret! 🚀"
    pwd = "StrongPassword123"
    s, n, ct = encrypt_text(msg, pwd)
    print("Encrypted (text):", len(ct), "bytes")
    print("Decrypted (text):", decrypt_text(s, n, ct, pwd))

    # Bytes test (binary payload)
    data = os.urandom(64)  # pretend this is compressed or any binary blob
    s2, n2, ct2 = encrypt_bytes(data, pwd)
    out = decrypt_bytes(s2, n2, ct2, pwd)
    print("Bytes roundtrip OK:", out == data)
