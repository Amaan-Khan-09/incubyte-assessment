"""Let administrators name their own event categories.

Revision ID: 0004
Revises: 0003
"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

FIXED = "('concert', 'conference', 'sports', 'theatre', 'other')"


def upgrade() -> None:
    op.drop_constraint("ck_events_category", "events", type_="check")
    op.alter_column("events", "category", type_=sa.String(length=30), existing_nullable=False)
    op.create_check_constraint("ck_events_category", "events", "trim(category) <> ''")


def downgrade() -> None:
    # Categories outside the old fixed list cannot be kept by the old schema.
    op.drop_constraint("ck_events_category", "events", type_="check")
    op.execute(f"UPDATE events SET category = 'other' WHERE category NOT IN {FIXED}")
    op.alter_column("events", "category", type_=sa.String(length=20), existing_nullable=False)
    op.create_check_constraint("ck_events_category", "events", f"category IN {FIXED}")
