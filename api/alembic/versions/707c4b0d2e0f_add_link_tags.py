"""add link tags

Revision ID: 707c4b0d2e0f
Revises: 2ae7e3f9b7dd
Create Date: 2026-11-19
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "707c4b0d2e0f"
down_revision: str | None = "2ae7e3f9b7dd"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("links", sa.Column("tags", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")))
    op.alter_column("links", "tags", server_default=None)


def downgrade() -> None:
    op.drop_column("links", "tags")
