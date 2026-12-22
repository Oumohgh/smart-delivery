from datetime import datetime

from sqlalchemy import String, ForeignKey, Enum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from .enums import RoleUtilisateur


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False)

    mot_de_passe_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    role: Mapped[RoleUtilisateur] = mapped_column(Enum(RoleUtilisateur, name="role_utilisateur"),nullable=False)

    date_creation: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())

    id_livreur: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id", ondelete="RESTRICT"),nullable=True,unique=True)

    id_client_expediteur: Mapped[int | None] = mapped_column(ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"),nullable=True,unique=True)

    livreur: Mapped["Livreur | None"] = relationship()

    client_expediteur: Mapped["ClientExpediteur | None"] = relationship()