"""add completed_at to tasks

Revision ID: a8d4c1f06e27
Revises: 302f46c87e92
Create Date: 2026-12-07 14:50:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a8d4c1f06e27"
down_revision: Union[str, Sequence[str], None] = "302f46c87e92"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("tasks", sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("tasks", "completed_at")
