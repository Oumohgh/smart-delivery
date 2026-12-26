"""Baseline of the initial logistics tables."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

ENUMS = {
    "statut_enum": ("CREE", "COLLECTE", "ENSTOCK", "ENTRANSIT", "LIVRE"),
    "priorite_enum": ("BASSE", "NORMALE", "HAUTE"),
    "user_role": ("CLIENT", "LIVREUR", "GESTIONNAIRE"),
}


def enum_type(name):
    values = ENUMS[name]
    if op.get_context().dialect.name == "postgresql":
        return postgresql.ENUM(*values, name=name, create_type=False)
    return sa.Enum(*values, name=name)


def timestamp(name):
    return sa.Column(name, sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)


def profile_fields():
    return [
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nom", sa.String(100), nullable=False),
        sa.Column("prenom", sa.String(100), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("telephone", sa.String(20), nullable=False),
        sa.Column("adresse", sa.String(255), nullable=False),
    ]


def upgrade():
    if op.get_context().dialect.name == "postgresql":
        for name in ENUMS:
            enum_type(name).create(op.get_bind(), checkfirst=False)

    op.create_table(
        "zones",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nom", sa.String, nullable=False, unique=True),
        sa.Column("code_postal", sa.String, nullable=False),
    )
    op.create_index("ix_zones_code_postal", "zones", ["code_postal"], unique=True)
    op.create_table("clientsExpediteurs", *profile_fields())
    op.create_index("ix_clientsExpediteurs_email", "clientsExpediteurs", ["email"], unique=True)
    op.create_table("destinataires", *profile_fields())
    op.create_table(
        "livreurs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nom", sa.String(100), nullable=False),
        sa.Column("prenom", sa.String(100), nullable=False),
        sa.Column("telephone", sa.String(20), nullable=False),
        sa.Column("vehicule", sa.String(100), nullable=False),
        sa.Column("zone_id", sa.Integer, sa.ForeignKey("zones.id"), nullable=False),
    )
    op.create_table(
        "colis",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("NumeroSuivi", sa.String, nullable=False, unique=True),
        sa.Column("Description", sa.String(150)),
        sa.Column("poids", sa.Numeric(10, 2), nullable=False),
        sa.Column("Status", enum_type("statut_enum"), nullable=False),
        sa.Column("Priorite", enum_type("priorite_enum"), nullable=False),
        sa.Column("Villedestination", sa.String, nullable=False),
        timestamp("Datecreation"),
        sa.Column("Cheminpreuvelivraison", sa.String),
        sa.Column("zone_id", sa.Integer, sa.ForeignKey("zones.id"), nullable=False),
        sa.Column("expediteur_id", sa.Integer, sa.ForeignKey("clientsExpediteurs.id"), nullable=False),
        sa.Column("destinataire_id", sa.Integer, sa.ForeignKey("destinataires.id")),
        sa.Column("livreur_id", sa.Integer, sa.ForeignKey("livreurs.id")),
    )
    op.create_table(
        "Historique",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("statut", enum_type("statut_enum"), nullable=False),
        timestamp("date_changement"),
        sa.Column("commentaire", sa.String(150)),
        sa.Column("colis_id", sa.Integer, sa.ForeignKey("colis.id"), nullable=False),
    )
    op.create_index("ix_Historique_colis_id", "Historique", ["colis_id"])
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", enum_type("user_role"), nullable=False),
        sa.Column("client_expediteur_id", sa.Integer, sa.ForeignKey("clientsExpediteurs.id"), unique=True),
        sa.Column("livreur_id", sa.Integer, sa.ForeignKey("livreurs.id"), unique=True),
        timestamp("created_at"),
        timestamp("updated_at"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    for table in ("zones", "clientsExpediteurs", "destinataires", "livreurs", "colis", "Historique", "users"):
        op.create_index(f"ix_{table}_id", table, ["id"])


def downgrade():
    for table in ("users", "Historique", "colis", "livreurs", "destinataires", "clientsExpediteurs", "zones"):
        op.drop_table(table)
    if op.get_context().dialect.name == "postgresql":
        for name in ENUMS:
            enum_type(name).drop(op.get_bind(), checkfirst=False)
