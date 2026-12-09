"""proposal parts

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-09 11:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.add_column(sa.Column("parts", sa.JSON(), nullable=True))
        batch.add_column(sa.Column("tone", sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch.add_column(sa.Column("length", sqlmodel.sql.sqltypes.AutoString(), nullable=True))
        batch.add_column(sa.Column("projects_used", sa.JSON(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("proposal") as batch:
        batch.drop_column("projects_used")
        batch.drop_column("length")
        batch.drop_column("tone")
        batch.drop_column("parts")
