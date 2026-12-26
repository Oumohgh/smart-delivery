
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(Integer,primary_key=True,index=True)

    nom: Mapped[str] = mapped_column(String(100),nullable=False)

    prenom: Mapped[str] = mapped_column(String(100),nullable=False)

    telephone: Mapped[str] = mapped_column(String(20),nullable=False)

    vehicule: Mapped[str] = mapped_column(String(100),nullable=False)

    # zone_id: Mapped[int] = mapped_column(Integer,ForeignKey("zones.id"),nullable=False,index=True)

    # Relationship with Zone
    # zone: Mapped["Zone"] = relationship("Zone",back_populates="livreurs")

    colis : Mapped[list["Colis"]] = relationship("Colis",back_populates="livreur", passive_deletes="all")




    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zones.id"),
        nullable=False
    )

    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="livreurs"
    )

    user: Mapped["User | None"] = relationship(
    "User",
    back_populates="livreur", passive_deletes="all",
    uselist=False
)