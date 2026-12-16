"""proposal status times

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-16 16:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0008"
down_revision: str | Sequence[str] | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Old rows stay NULL: the real times were never recorded, so they are not guessed here.
    with op.batch_alter_table("proposal") as batch:
        batch.add_column(sa.Column("sent_at", sa.DateTime(), nullable=True))
        batch.add_column(sa.Column("replied_at", sa.DateTime(), nullable=True))
        batch.add_column(sa.Column("closed_at", sa.DateTime(), nullable=True))
        batch.create_index("ix_proposal_sent_at", ["sent_at"])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.drop_index("ix_proposal_sent_at")
        batch.drop_column("closed_at")
        batch.drop_column("replied_at")
        batch.drop_column("sent_at")
