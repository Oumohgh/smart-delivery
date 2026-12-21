import bcrypt
import jwt

from datetime import datetime, timedelta, timezone
from .config import settings


ALGORITHM = "HS256"
def hash_password(password: str) -> str:

    password_bytes = password.encode("utf-8")

    if len(password) < 8 or len(password_bytes) > 72:
    