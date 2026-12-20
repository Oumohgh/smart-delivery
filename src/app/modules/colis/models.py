from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    Numeric,
    Enum,
    DateTime,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from .enum import StatutColis, PrioriteColis


class Colis(Base):
    __tablename__ = "colis"

    __table_args__ = (
        CheckConstraint("poids > 0 AND poids <= 99999999.99", name="ck_colis_poids"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    numero_suivi: Mapped[str] = mapped_column(
        String(50),
        unique=True
    )

    description: Mapped[str] = mapped_column(Text)

    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="ck_colis_statut", native_enum=False, create_constraint=True),
        server_default=StatutColis.CREE.value,
    )

    priorite: Mapped[PrioriteColis] = mapped_column(
        Enum(PrioriteColis, name="ck_colis_priorite", native_enum=False, create_constraint=True),
        server_default=PrioriteColis.NORMALE.value,
    )

    ville_destination: Mapped[str] = mapped_column(String(100))

    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now())

    chemin_preuve_livraison: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True)

    # Foreign keys

    id_client: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="RESTRICT"), index=True)

    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id", ondelete="RESTRICT"), index=True)

    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id", ondelete="RESTRICT"), index=True)

    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="RESTRICT"), index=True,
    )

    # Relationships

    client: Mapped["Client"] = relationship(back_populates="colis")
    destinataire: Mapped["Destinataire"] = relationship(back_populates="colis")
    zone: Mapped["Zone"] = relationship(back_populates="colis")
    livreur: Mapped["Livreur | None"] = relationship(back_populates="colis")
    historiques: Mapped[list["HistoriqueLivraison"]] = relationship(
        back_populates="colis", cascade="all, delete", passive_deletes=True,
    )

    @property
    def preuve_deposee(self) -> bool:
        return self.chemin_preuve_livraison is not None
