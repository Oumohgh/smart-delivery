from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Destinataire(Base):
    __tablename__ = "destinataires"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255))
    telephone: Mapped[str] = mapped_column(String(30))
    adresse: Mapped[str] = mapped_column(String(255))

    colis: Mapped[list["Colis"]] = relationship(back_populates="destinataire",passive_deletes="all")