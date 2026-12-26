from fastapi import APIRouter, Depends, status

from app.core.Enums import UserRole
from app.modules.auth.dependencies import get_current_user, get_user_service, require_roles
from app.modules.auth.models import User
from app.modules.auth.schemas import TokenResponse, UserCreate, UserLogin, UserResponse
from app.modules.auth.services import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.GESTIONNAIRE))],
)
def register(data: UserCreate, service: AuthService = Depends(get_user_service)):
    return service.register(data)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, service: AuthService = Depends(get_user_service)):
    return service.login(data)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
