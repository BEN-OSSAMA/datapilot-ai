"""Owner access is inherited from the immutable snapshot."""

import sqlalchemy as sa
from alembic import op

revision = "0002_reports"
down_revision = "0001_snapshots"


def upgrade():
    op.create_table(
        "reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "snapshot_id", sa.String(36), sa.ForeignKey("snapshots.id"), nullable=False
        ),
        sa.Column("created", sa.Text(), nullable=False),
        sa.Column("payload", sa.Text(), nullable=False),
    )
    op.create_index("reports_snapshot_created", "reports", ["snapshot_id", "created"])


def downgrade():
    raise RuntimeError("Archive decision reports and restore a validated backup")
