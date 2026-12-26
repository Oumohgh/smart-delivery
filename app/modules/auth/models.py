from sqlalchemy import (
    String,
    Boolean,
    Enum,
    ForeignKey,
    UniqueConstraint
)
from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.core.Enums import UserRole





class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"),
        nullable=False
    )
    

    client_expediteur_id: Mapped[int | None] = mapped_column(
        ForeignKey("clientsExpediteurs.id"),
        unique=True,
        nullable=True
    )

    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"),
        unique=True,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    client_expediteur: Mapped["ClientExpediteur | None"] = relationship(
        "ClientExpediteur",
        back_populates="user",
        uselist=False
    )

    livreur: Mapped["Livreur | None"] = relationship(
    "Livreur",
    back_populates="user",
    uselist=False
)