
from app.modules.auth.schemas import UserCreate, UserResponse, UserLogin, TokenResponse


class AuthService:

    def register(self, data: UserCreate) -> UserResponse:
        raise NotImplementedError

    def login(self, data: UserLogin) -> TokenResponse:
        raise NotImplementedError
