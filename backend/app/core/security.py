"""Password hashing and JWT authentication helpers.

Uses Argon2 via pwdlib when available, with a safe stdlib PBKDF2-HMAC-SHA256
fallback so security tests work even in minimal Python environments.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt

from .config import get_settings

try:
    from pwdlib import PasswordHash

    _password_hasher = PasswordHash.recommended()
    _HAS_ARGON2 = True
except Exception:
    _password_hasher = None
    _HAS_ARGON2 = False

_PBKDF2_PREFIX = "pbkdf2_sha256"
_PBKDF2_ITERATIONS = 260_000


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2 (preferred) or PBKDF2-SHA256."""
    if _HAS_ARGON2 and _password_hasher is not None:
        return _password_hasher.hash(password)
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return (
        f"{_PBKDF2_PREFIX}${_PBKDF2_ITERATIONS}$"
        f"{base64.b64encode(salt).decode('ascii')}${base64.b64encode(digest).decode('ascii')}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time verification against Argon2 or PBKDF2-SHA256 hashes."""
    if stored_hash.startswith(f"{_PBKDF2_PREFIX}$"):
        try:
            _, iters_s, salt_b64, digest_b64 = stored_hash.split("$", 3)
            salt = base64.b64decode(salt_b64.encode("ascii"))
            expected = base64.b64decode(digest_b64.encode("ascii"))
            candidate = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iters_s))
            return hmac.compare_digest(candidate, expected)
        except Exception:
            return False
    if _HAS_ARGON2 and _password_hasher is not None:
        try:
            return _password_hasher.verify(password, stored_hash)
        except Exception:
            return False
    return False


def create_access_token(subject: str, extra_claims: Optional[Dict[str, Any]] = None) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.PyJWTError:
        return None
