"""parsed job fields

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-08 14:44:48.600099

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("job") as batch:
        batch.add_column(sa.Column("parsed", sa.JSON(), nullable=True))
        batch.add_column(sa.Column("parsed_at", sqlmodel.sql.sqltypes.UTCDateTime(), nullable=True))
        batch.add_column(
            sa.Column("parsed_with_llm", sa.Boolean(), nullable=False, server_default=sa.false())
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("job") as batch:
        batch.drop_column("parsed_with_llm")
        batch.drop_column("parsed_at")
        batch.drop_column("parsed")
