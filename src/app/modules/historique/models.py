from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enum import StatutColis


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), index=True)
    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="ck_historique_statut", native_enum=False, create_constraint=True)
    )
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    commentaire: Mapped[str] = mapped_column(Text)

    colis: Mapped["Colis"] = relationship(back_populates="historiques")
