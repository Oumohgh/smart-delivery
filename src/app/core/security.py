import bcrypt
import jwt

from datetime import datetime, timedelta, timezone
from .config import settings


ALGORITHM = "HS256"

def hash_password(password: str) -> str:

    password_bytes = password.encode("utf-8")
    if len(password) < 8 or len(password_bytes) > 72:
        raise ValueError("Invalid password length")
    salt = bcrypt.gensalt()

    hashed_password = bcrypt.hashpw(password_bytes, salt)

    return hashed_password.decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:

    password_bytes = password.encode("utf-8")

    if len(password_bytes) > 72:
        return False

    return bcrypt.checkpw(
        password_bytes,
        hashed_password.encode("utf-8")
    )


def create_access_token(utilisateur_id: int, role: str) -> str:

    now = datetime.now(timezone.utc)

    expiration = now + timedelta(
        minutes=settings.JWT_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(utilisateur_id),
        "role": role,
        "iat": now,
        "exp": expiration
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_access_token(token: str) -> dict:

    return jwt.decode(token,settings.JWT_SECRET_KEY,algorithms=[ALGORITHM],options={"require": ["sub", "exp"]})