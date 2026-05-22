"""billing and exports schema

Revision ID: 20260522_0006
Revises: 20260418_0005
Create Date: 2026-05-22
"""
from alembic import op
import sqlalchemy as sa


revision = "20260522_0006"
down_revision = "20260418_0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "organizations",
        sa.Column("subscription_status", sa.String(length=32), nullable=False, server_default="inactive"),
    )
    op.add_column(
        "organizations",
        sa.Column("subscription_expires_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "organization_payments",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("org_id", sa.Integer(), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("yookassa_payment_id", sa.String(length=128), nullable=False, unique=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False, server_default="RUB"),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_organization_payments_org_id", "organization_payments", ["org_id"])
    op.create_index("ix_organization_payments_status", "organization_payments", ["status"])
    op.create_index(
        "ix_organization_payments_yookassa_payment_id",
        "organization_payments",
        ["yookassa_payment_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_organization_payments_yookassa_payment_id", table_name="organization_payments")
    op.drop_index("ix_organization_payments_status", table_name="organization_payments")
    op.drop_index("ix_organization_payments_org_id", table_name="organization_payments")
    op.drop_table("organization_payments")

    op.drop_column("organizations", "subscription_expires_at")
    op.drop_column("organizations", "subscription_status")
