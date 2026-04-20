"""fix roles: add moderator, guest; rename organization_admin

Revision ID: 20260418_0004
Revises: 20260418_0003
Create Date: 2026-04-18
"""
from alembic import op
import sqlalchemy as sa

revision = "20260418_0004"
down_revision = "20260418_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    roles_table = sa.table("roles", sa.column("name", sa.String()))

    op.execute(
        sa.update(roles_table)
        .where(roles_table.c.name == "organization_admin")
        .values(name="moderator")
    )

    conn = op.get_bind()
    existing = {row[0] for row in conn.execute(sa.text("SELECT name FROM roles"))}

    missing = {"guest", "moderator", "user", "volunteer", "admin"} - existing
    if missing:
        op.bulk_insert(roles_table, [{"name": r} for r in missing])


def downgrade() -> None:
    roles_table = sa.table("roles", sa.column("name", sa.String()))
    op.execute(
        sa.update(roles_table)
        .where(roles_table.c.name == "moderator")
        .values(name="organization_admin")
    )
    op.execute(sa.text("DELETE FROM roles WHERE name = 'guest'"))
