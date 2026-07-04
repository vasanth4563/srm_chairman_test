"""add due_date and repeat to tasks

Revision ID: c4a1d2e8b5f0
Revises: b3d5e7f9a1c3
Create Date: 2026-07-04 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c4a1d2e8b5f0'
down_revision: Union[str, None] = 'b3d5e7f9a1c3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('tasks', sa.Column('due_date', sa.Date(), nullable=True))
    op.add_column('tasks', sa.Column('repeat', sa.String(20), nullable=False, server_default='daily'))

    # Existing seeded tasks get today's date and daily repeat so they keep showing every day
    op.execute(sa.text("UPDATE tasks SET due_date = CURRENT_DATE WHERE due_date IS NULL"))


def downgrade() -> None:
    op.drop_column('tasks', 'repeat')
    op.drop_column('tasks', 'due_date')
