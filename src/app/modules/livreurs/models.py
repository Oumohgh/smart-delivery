from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    telephone: Mapped[str] = mapped_column(String(30))
    vehicule: Mapped[str] = mapped_column(String(100))

    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id", ondelete="RESTRICT"), index=True)

    zone: Mapped["Zone"] = relationship(back_populates="livreurs")

    colis: Mapped[list["Colis"]] = relationship(back_populates="livreur",passive_deletes="all")
