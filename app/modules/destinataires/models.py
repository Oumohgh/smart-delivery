
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Destinataire(Base):
    __tablename__ = "destinataires"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    nom: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    prenom: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    telephone: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    adresse: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    owner_id: Mapped[int | None] = mapped_column(ForeignKey("clientsExpediteurs.id"), index=True)

    colis: Mapped[list["Colis"]] = relationship("Colis",back_populates="destinataire", passive_deletes="all")
