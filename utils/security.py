import hashlib
import hmac
import os

ITERATIONS = 100_000
HASH_NAME = "sha256"


def hash_password(password: str) -> tuple[bytes, bytes]:
    if not password:
        raise ValueError("La contraseña no puede estar vacía.")

    salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        HASH_NAME,
        password.encode("utf-8"),
        salt,
        ITERATIONS,
    )
    return password_hash, salt


def verify_password(
    password: str,
    stored_hash: bytes | bytearray | memoryview,
    stored_salt: bytes | bytearray | memoryview,
) -> bool:
    if not password or not stored_hash or not stored_salt:
        return False

    candidate_hash = hashlib.pbkdf2_hmac(
        HASH_NAME,
        password.encode("utf-8"),
        bytes(stored_salt),
        ITERATIONS,
    )
    return hmac.compare_digest(candidate_hash, bytes(stored_hash))