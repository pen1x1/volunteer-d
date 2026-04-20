"""add full_name to users

Revision ID: 20260418_0003
Revises: 20260417_0002
Create Date: 2026-04-18
"""
from alembic import op
import sqlalchemy as sa


revision = "20260418_0003"
down_revision = "20260417_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("full_name", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "full_name")
