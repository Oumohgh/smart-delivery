"""Create the six SDMS tables after the original empty revision."""

from alembic import op
import sqlalchemy as sa

revision = "65ab7ae5bb21"
down_revision = "4eb48d7dd6df"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "zones",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nom", sa.String(100), nullable=False),
        sa.Column("code_postal", sa.String(10), nullable=False, unique=True),
    )
    op.create_table(
        "clients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nom", sa.String(100), nullable=False),
        sa.Column("prenom", sa.String(100), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("telephone", sa.String(30), nullable=False),
        sa.Column("adresse", sa.String(255), nullable=False),
    )
    op.create_table(
        "destinataires",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nom", sa.String(100), nullable=False),
        sa.Column("prenom", sa.String(100), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("telephone", sa.String(30), nullable=False),
        sa.Column("adresse", sa.String(255), nullable=False),
    )
    op.create_table(
        "livreurs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nom", sa.String(100), nullable=False),
        sa.Column("prenom", sa.String(100), nullable=False),
        sa.Column("telephone", sa.String(30), nullable=False),
        sa.Column("vehicule", sa.String(100), nullable=False),
        sa.Column("id_zone", sa.Integer(), sa.ForeignKey("zones.id", ondelete="RESTRICT"), nullable=False),
    )
    op.create_index("ix_livreurs_id_zone", "livreurs", ["id_zone"])
    op.create_table(
        "colis",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("numero_suivi", sa.String(50), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("poids", sa.Numeric(10, 2), nullable=False),
        sa.Column("statut", sa.String(10), nullable=False, server_default="CREE"),
        sa.Column("priorite", sa.String(7), nullable=False, server_default="NORMALE"),
        sa.Column("ville_destination", sa.String(100), nullable=False),
        sa.Column("date_creation", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("chemin_preuve_livraison", sa.String(255), nullable=True),
        sa.Column("id_client", sa.Integer(), sa.ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False),
        sa.Column(
            "id_destinataire", sa.Integer(), sa.ForeignKey("destinataires.id", ondelete="RESTRICT"), nullable=False,
        ),
        sa.Column("id_zone", sa.Integer(), sa.ForeignKey("zones.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("id_livreur", sa.Integer(), sa.ForeignKey("livreurs.id", ondelete="RESTRICT"), nullable=True),
        sa.CheckConstraint("poids > 0 AND poids <= 99999999.99", name="ck_colis_poids"),
        sa.CheckConstraint(
            "statut IN ('CREE', 'COLLECTE', 'EN_STOCK', 'EN_TRANSIT', 'LIVRE')", name="ck_colis_statut",
        ),
        sa.CheckConstraint("priorite IN ('BASSE', 'NORMALE', 'HAUTE')", name="ck_colis_priorite"),
    )
    for name in ("id_client", "id_destinataire", "id_zone", "id_livreur"):
        op.create_index(f"ix_colis_{name}", "colis", [name])
    op.create_table(
        "historique_livraison",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("id_colis", sa.Integer(), sa.ForeignKey("colis.id", ondelete="CASCADE"), nullable=False),
        sa.Column("statut", sa.String(10), nullable=False),
        sa.Column("date_changement", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("commentaire", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "statut IN ('CREE', 'COLLECTE', 'EN_STOCK', 'EN_TRANSIT', 'LIVRE')", name="ck_historique_statut",
        ),
    )
    op.create_index("ix_historique_livraison_id_colis", "historique_livraison", ["id_colis"])


def downgrade() -> None:
    for table in ("historique_livraison", "colis", "livreurs", "destinataires", "clients", "zones"):
        op.drop_table(table)
