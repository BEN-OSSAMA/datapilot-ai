"""Adopt existing SQL ledger without replacing snapshots."""

from pathlib import Path

from alembic import op
from sqlalchemy import text

revision = "0001_snapshots"
down_revision = None


def upgrade():
    conn = op.get_bind()
    conn.execute(
        text("CREATE TABLE IF NOT EXISTS migrations (version VARCHAR(100) PRIMARY KEY)")
    )
    for name in ("001_snapshots.sql", "002_owner_created.sql"):
        if not conn.scalar(
            text("SELECT 1 FROM migrations WHERE version=:v"), {"v": name}
        ):
            conn.execute(text((Path(__file__).parents[1] / name).read_text()))
            conn.execute(text("INSERT INTO migrations VALUES (:v)"), {"v": name})


def downgrade():
    raise RuntimeError("Restore a validated backup to revert the baseline")
