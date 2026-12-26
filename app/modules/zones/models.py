
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Zone(Base):
    __tablename__ = "zones"

    # Columns
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    nom: Mapped[str] = mapped_column(
        String,
        nullable=False,
        unique=True
    )

    code_postal: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    colis: Mapped[list["Colis"]] = relationship(back_populates="zone", passive_deletes="all")

    livreurs : Mapped[list["Livreur"]] = relationship("Livreur",back_populates="zone", passive_deletes="all")

