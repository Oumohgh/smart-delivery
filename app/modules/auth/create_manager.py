import argparse
from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.exc import IntegrityError

import app.core.models  # noqa: F401
from app.core.Enums import UserRole
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository


def main() -> None:
    parser = argparse.ArgumentParser(description="Créer un gestionnaire SmartLogi.")
    parser.add_argument("--email", required=True)
    args = parser.parse_args()
    try:
        email = TypeAdapter(EmailStr).validate_python(args.email).lower()
    except ValidationError:
        parser.error("Adresse e-mail invalide.")

    password = getpass("Mot de passe (12 à 128 caractères) : ")
    if not 12 <= len(password) <= 128 or password != getpass("Confirmation : "):
        parser.error("Le mot de passe est trop court, trop long ou différent de la confirmation.")

    with SessionLocal() as db:
        repository = UserRepository(db)
        if repository.get_by_email(email):
            parser.error("Un compte utilise déjà cette adresse.")
        try:
            repository.create(User(email=email, role=UserRole.GESTIONNAIRE, hashed_password=hash_password(password)))
        except IntegrityError:
            parser.error("Le compte existe déjà.")

    print("Compte gestionnaire créé.")


if __name__ == "__main__":
    main()
