"""Add private proofs and sender-scoped recipient profiles."""

import sqlalchemy as sa
from alembic import op

revision = "0002_proofs_recipient_scope"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("destinataires") as batch:
        batch.add_column(sa.Column("owner_id", sa.Integer, sa.ForeignKey(
            "clientsExpediteurs.id", name="fk_destinataires_owner"
        )))
        batch.create_index("ix_destinataires_owner_id", ["owner_id"])

    op.create_table(
        "colis_preuves",
        sa.Column("colis_id", sa.Integer, sa.ForeignKey("colis.id"), primary_key=True),
        sa.Column("media_type", sa.String(40), nullable=False),
        sa.Column("contenu", sa.LargeBinary(), nullable=False),
        sa.Column("date_upload", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade():
    op.drop_table("colis_preuves")
    with op.batch_alter_table("destinataires") as batch:
        batch.drop_index("ix_destinataires_owner_id")
        batch.drop_constraint("fk_destinataires_owner", type_="foreignkey")
        batch.drop_column("owner_id")
