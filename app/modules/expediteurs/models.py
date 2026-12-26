
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ClientExpediteur(Base):
    __tablename__ = "clientsExpediteurs"

    id: Mapped[int] = mapped_column(Integer,primary_key=True,index=True)

    nom: Mapped[str] = mapped_column(String(100),nullable=False)

    prenom: Mapped[str] = mapped_column(String(100),nullable=False)

    email: Mapped[str] = mapped_column(String(255),unique=True,nullable=False,index=True)

    telephone: Mapped[str] = mapped_column(String(20),nullable=False)

    adresse: Mapped[str] = mapped_column(String(255),nullable=False)

    colis : Mapped[list["Colis"]] = relationship("Colis",back_populates="expediteur", passive_deletes="all")

    user: Mapped["User | None"] = relationship(
    "User",
    back_populates="client_expediteur", passive_deletes="all",
    uselist=False
)
