"""Passwords (bcrypt), login tokens (JWT, HS256) and field encryption (Fernet)."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken

from backend.config import FERNET_KEY, JWT_EXPIRE_MINUTES, JWT_SECRET

try:
    _fernet = Fernet(FERNET_KEY.encode())
except ValueError:
    raise RuntimeError("FERNET_KEY in .env is not a valid Fernet key. Run: python -m scripts.make_env") from None

BCRYPT_MAX_BYTES = 72  # bcrypt only uses the first 72 bytes and rejects longer input


# ---------- passwords ----------
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password: str, password_hash: str) -> bool:
    data = password.encode()
    if len(data) > BCRYPT_MAX_BYTES:
        return False
    return bcrypt.checkpw(data, password_hash.encode())


# ---------- JWT ----------
def create_token(user_id: int, role: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "role": role, "exp": expires}, JWT_SECRET, algorithm="HS256")


def read_token(token: str) -> int | None:
    """Return the user id inside a valid token, or None if the token is bad or expired."""
    try:
        claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"], options={"require": ["sub", "exp"]})
        return int(claims["sub"])
    except (jwt.PyJWTError, ValueError, TypeError):
        return None


# ---------- Fernet ----------
def encrypt(text: str) -> str:
    return _fernet.encrypt(text.encode()).decode()


def decrypt(token: str) -> str | None:
    """None means the value was encrypted with a different FERNET_KEY."""
    try:
        return _fernet.decrypt(token.encode()).decode()
    except InvalidToken:
        return None
