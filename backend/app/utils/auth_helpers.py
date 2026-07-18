import os
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
from dotenv import load_dotenv
import hashlib
import secrets

load_dotenv()

logger = logging.getLogger("airguardian.utils.auth")

JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-key-for-hackathon-air-guardian-2026")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

# We use a secure, lightweight salted SHA-256 algorithm for passwords.
# This avoids passlib/bcrypt C-extension version compatibility crashes (such as bcrypt 5.x 72-byte ValueError)
# and Windows Group Policy DLL load blocks, making the deployment 100% stable.
_use_fallback = True

def hash_password(password: str) -> str:
    """Hash password using stable SHA256 fallback."""
    salt = secrets.token_hex(16)
    val = hashlib.sha256((salt + password).encode('utf-8')).hexdigest()
    return f"pbsha256${salt}${val}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password matching."""
    try:
        parts = hashed_password.split("$")
        if len(parts) == 3 and parts[0] == "pbsha256":
            salt = parts[1]
            stored_val = parts[2]
            calc_val = hashlib.sha256((salt + plain_password).encode('utf-8')).hexdigest()
            return secrets.compare_digest(stored_val, calc_val)
    except Exception:
        return False
    return False

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Generate JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT access token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except Exception:
        return None
