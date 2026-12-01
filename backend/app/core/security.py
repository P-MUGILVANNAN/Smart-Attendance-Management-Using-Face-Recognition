import base64
import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any, List, Optional, Union
import bcrypt
import jwt
from cryptography.fernet import Fernet
from backend.app.core.config import settings

# Direct modern bcrypt implementation (bypasses passlib wrap-check bug in bcrypt 5.0+)
def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        password_bytes = plain_password.encode('utf-8')[:72]
        hash_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    password_bytes = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

# Biometric encryption key derived from SECRET_KEY
def _get_fernet_key(secret: str) -> bytes:
    key_bytes = hashlib.sha256(secret.encode()).digest()
    return base64.urlsafe_b64encode(key_bytes)

fernet = Fernet(_get_fernet_key(settings.SECRET_KEY))

def create_access_token(subject: Union[str, Any], role: str, expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "role": role,
        "type": "access"
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(subject: Union[str, Any], role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "role": role,
        "type": "refresh"
    }
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

# Biometric Template Encryption
def encrypt_embedding(embedding: List[float]) -> str:
    """Encrypt face embedding vector before persistent database/disk storage."""
    raw_json = json.dumps(embedding).encode("utf-8")
    encrypted_bytes = fernet.encrypt(raw_json)
    return encrypted_bytes.decode("utf-8")

def decrypt_embedding(encrypted_str: str) -> List[float]:
    """Decrypt biometric template back to float vector in memory during verification."""
    decrypted_bytes = fernet.decrypt(encrypted_str.encode("utf-8"))
    return json.loads(decrypted_bytes.decode("utf-8"))
