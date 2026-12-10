"""proposal critique

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-10 10:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0007"
down_revision: str | Sequence[str] | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.add_column(sa.Column("critique", sa.JSON(), nullable=True))
        batch.add_column(sa.Column("first_score", sa.Float(), nullable=True))
        batch.add_column(sa.Column("revisions", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.drop_column("revisions")
        batch.drop_column("first_score")
        batch.drop_column("critique")
