from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    Numeric,
    Enum,
    DateTime,
    CheckConstraint,
    fun)

from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from .enums import StatutColis, PrioriteColis


class Colis(Base):
    __tablename__ = "colis"

    __table_args__ = (CheckConstraint("poids > 0", name="ck_colis_poids"),)

    id: Mapped[int] = mapped_column(primary_key=True)

    numero_suivi: Mapped[str] = mapped_column(
        String(50),
        unique=True
    )

    description: Mapped[str] = mapped_column(Text)

    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, native_enum=False, create_constraint=True),
        default=StatutColis.CREE
    )

    priorite: Mapped[PrioriteColis] = mapped_column(
        Enum(PrioriteColis, native_enum=False, create_constraint=True),
        default=PrioriteColis.NORMALE)

    ville_destination: Mapped[str] = mapped_column(String(100))

    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now())

    chemin_preuve_livraison: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True)

    # Foreign keys

    id_client: Mapped[int] = mapped_column(
        ForeignKey("clients.id"))

    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id"))

    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id"))

    id_livreur: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"),nullable=True)

    # Relationships

    client: Mapped["Client"] = relationship(back_populates="colis")
    destinataire: Mapped["Destinataire"] = relationship(back_populates="colis")
    zone: Mapped["Zone"] = relationship(back_populates="colis")
    livreur: Mapped[Optional["Livreur"]] = relationship(back_populates="colis")
    historiques: Mapped[list["HistoriqueLivraison"]] = relationship(back_populates="colis",cascade="all, delete",passive_deletes=True)


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"))
    statut: Mapped[StatutColis] = mapped_column(Enum(StatutColis, native_enum=False, create_constraint=True))
    date_changement: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())
    commentaire: Mapped[str | None] = mapped_column(Text,nullable=True)
    colis: Mapped["Colis"] = relationship(back_populates="historiques")