"""job dedupe and filter columns

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-08 14:20:06.934309

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Batch mode so SQLite rebuilds the table; existing rows get the server defaults.
    with op.batch_alter_table("job") as batch:
        batch.add_column(
            sa.Column("canonical_url", sqlmodel.sql.sqltypes.AutoString(), nullable=True)
        )
        batch.add_column(
            sa.Column("seen_count", sa.Integer(), nullable=False, server_default=sa.text("1"))
        )
        batch.add_column(
            sa.Column(
                "last_seen_at",
                sqlmodel.sql.sqltypes.UTCDateTime(),
                nullable=False,
                server_default=sa.func.current_timestamp(),
            )
        )
        batch.create_index(batch.f("ix_job_canonical_url"), ["canonical_url"], unique=False)
        batch.create_index(batch.f("ix_job_created_at"), ["created_at"], unique=False)
        batch.create_index(batch.f("ix_job_platform"), ["platform"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("job") as batch:
        batch.drop_index(batch.f("ix_job_platform"))
        batch.drop_index(batch.f("ix_job_created_at"))
        batch.drop_index(batch.f("ix_job_canonical_url"))
        batch.drop_column("last_seen_at")
        batch.drop_column("seen_count")
        batch.drop_column("canonical_url")
