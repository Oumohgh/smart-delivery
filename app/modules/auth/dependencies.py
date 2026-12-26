from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.services_impl import AuthServiceImpl
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.modules.auth.models import User
from app.core.Enums import UserRole
from app.modules.auth.repository import UserRepository
from app.core.security import decode_access_token
from typing import Callable


def get_user_service(db: Session = Depends(get_db)):
    return AuthServiceImpl(db)

    


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db)
) -> User:

    # 1. Check whether the Authorization header exists
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 2. Extract the JWT
    token = credentials.credentials

    # 3. Decode and validate the JWT
    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])

    except (ValueError, TypeError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 4. Retrieve the user from the database
    repository = UserRepository(db)
    user = repository.get_by_id(user_id)

    # 5. Ensure the user still exists
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user

def require_roles(*allowed_roles: UserRole) -> Callable:

    def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action"
            )

        return current_user

    return role_checker
