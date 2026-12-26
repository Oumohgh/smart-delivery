from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.Enums import UserRole
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import TokenResponse, UserCreate, UserLogin, UserResponse
from app.modules.auth.services import AuthService
from app.modules.expediteurs.models import ClientExpediteur
from app.modules.livreurs.models import Livreur


class AuthServiceImpl(AuthService):
    def __init__(self, db: Session):
        self.db = db
        self.repository = UserRepository(db)

    def register(self, data: UserCreate) -> UserResponse:
        if data.role == UserRole.CLIENT and data.client_expediteur_id and data.livreur_id is None:
            if self.db.get(ClientExpediteur, data.client_expediteur_id) is None:
                raise HTTPException(404, "Profil expéditeur introuvable.")
        elif data.role == UserRole.LIVREUR and data.livreur_id and data.client_expediteur_id is None:
            if self.db.get(Livreur, data.livreur_id) is None:
                raise HTTPException(404, "Profil livreur introuvable.")
        else:
            raise HTTPException(400, "Le rôle doit correspondre à un seul profil client ou livreur.")

        email = str(data.email).strip().lower()
        if self.repository.get_by_email(email):
            raise HTTPException(409, "Cette adresse e-mail est déjà utilisée.")
        user = self.repository.create(
            User(
                email=email,
                hashed_password=hash_password(data.password),
                role=data.role,
                client_expediteur_id=data.client_expediteur_id,
                livreur_id=data.livreur_id,
            )
        )
        return UserResponse.model_validate(user)

    def login(self, data: UserLogin) -> TokenResponse:
        user = self.repository.get_by_email(str(data.email).strip().lower())
        if user is None or not verify_password(data.password, user.hashed_password):
            raise HTTPException(401, "Identifiants incorrects.", headers={"WWW-Authenticate": "Bearer"})
        return TokenResponse(access_token=create_access_token(user.id, user.role.value))
