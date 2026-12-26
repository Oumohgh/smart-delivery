from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, LargeBinary, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.Enums import Priorite, Statut
from app.core.database import Base


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    NumeroSuivi: Mapped[str] = mapped_column(String, unique=True)
    Description: Mapped[str | None] = mapped_column(String(150))
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    Status: Mapped[Statut] = mapped_column(Enum(Statut, name="statut_enum"))
    Priorite: Mapped[Priorite] = mapped_column(Enum(Priorite, name="priorite_enum"))
    Villedestination: Mapped[str] = mapped_column(String)
    Datecreation: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    Cheminpreuvelivraison: Mapped[str | None] = mapped_column(String)

    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"))
    expediteur_id: Mapped[int] = mapped_column(ForeignKey("clientsExpediteurs.id"))
    destinataire_id: Mapped[int | None] = mapped_column(ForeignKey("destinataires.id"))
    livreur_id: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"))

    historique: Mapped[list["HistoriqueLivraison"]] = relationship(
        back_populates="colis", cascade="all, delete-orphan",
        order_by="(HistoriqueLivraison.date_changement, HistoriqueLivraison.id)",
    )
    zone: Mapped["Zone"] = relationship(back_populates="colis")
    expediteur: Mapped["ClientExpediteur"] = relationship(back_populates="colis")
    destinataire: Mapped["Destinataire | None"] = relationship(back_populates="colis")
    livreur: Mapped["Livreur | None"] = relationship(back_populates="colis")


class PreuveLivraison(Base):
    __tablename__ = "colis_preuves"

    colis_id: Mapped[int] = mapped_column(ForeignKey("colis.id"), primary_key=True)
    media_type: Mapped[str] = mapped_column(String(40))
    contenu: Mapped[bytes] = mapped_column(LargeBinary)
    date_upload: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
