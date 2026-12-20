import os
from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

ALGORITHM = "HS256"


def secret_key() -> str:
    key = os.environ.get("SECRET_KEY", "")
    if len(key) < 32:
        raise RuntimeError("SECRET_KEY не задан или короче 32 символов")
    return key


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_token(subject: str, role: str, kind: str = "access", ttl: timedelta = timedelta(minutes=15)) -> str:
    now = datetime.now(UTC)
    payload = {"sub": subject, "role": role, "type": kind, "iat": now, "exp": now + ttl}
    return jwt.encode(payload, secret_key(), algorithm=ALGORITHM)


def decode_token(token: str, kind: str = "access") -> dict:
    payload = jwt.decode(token, secret_key(), algorithms=[ALGORITHM], options={"require": ["sub", "exp", "type"]})
    if payload["type"] != kind:
        raise jwt.InvalidTokenError("Неверный тип токена")
    return payload
