
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    Enum as SQLAlchemyEnum,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.Enums import Statut


class HistoriqueLivraison(Base):
    __tablename__ = "Historique"

    id: Mapped[int] = mapped_column(Integer,primary_key=True,index=True)

    statut: Mapped[Statut] = mapped_column(SQLAlchemyEnum(Statut, name="statut_enum"),nullable=False)

    date_changement: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False,server_default=func.now())

    commentaire: Mapped[str | None] = mapped_column(String(150),nullable=True)

    colis_id: Mapped[int] = mapped_column(Integer,ForeignKey("colis.id"),nullable=False,index=True)

    colis = relationship("Colis",back_populates="historique")
