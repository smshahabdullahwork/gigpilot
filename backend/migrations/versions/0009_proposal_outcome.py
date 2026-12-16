"""proposal outcome

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-16 16:45:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0009"
down_revision: str | Sequence[str] | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.add_column(sa.Column("connects_spent", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("earned_amount", sa.Float(), nullable=True))
        batch.add_column(sa.Column("earned_currency", sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.drop_column("earned_currency")
        batch.drop_column("earned_amount")
        batch.drop_column("connects_spent")
