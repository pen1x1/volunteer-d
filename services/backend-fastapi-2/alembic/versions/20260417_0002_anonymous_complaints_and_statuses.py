"""anonymous complaints and fixed statuses

Revision ID: 20260417_0002
Revises: 20260417_0001
Create Date: 2026-04-17
"""
from alembic import op
import sqlalchemy as sa


revision = "20260417_0002"
down_revision = "20260417_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "objects",
        sa.Column("external_id", sa.String(length=128), nullable=True),
    )
    op.add_column(
        "objects",
        sa.Column("source", sa.String(length=32), nullable=False, server_default=sa.text("'manual'")),
    )
    op.create_index(op.f("ix_objects_external_id"), "objects", ["external_id"], unique=False)
    op.create_check_constraint(
        "ck_objects_source",
        "objects",
        "source IN ('manual', 'yandex', '2gis')",
    )
    op.create_unique_constraint(
        "uq_objects_source_external_id",
        "objects",
        ["source", "external_id"],
    )

    op.alter_column(
        "complaints",
        "user_id",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.create_check_constraint(
        "ck_complaints_status",
        "complaints",
        "status IN ('new', 'in_review', 'approved', 'rejected', 'converted_to_task')",
    )

    op.execute(sa.text("UPDATE tasks SET status = 'new' WHERE status = 'open'"))
    op.add_column(
        "tasks",
        sa.Column("accepted_by_org_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "tasks",
        sa.Column("accepted_by_user_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "tasks",
        sa.Column("accepted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.alter_column(
        "tasks",
        "status",
        existing_type=sa.String(length=32),
        server_default=sa.text("'new'"),
        existing_server_default=sa.text("'open'"),
    )
    op.create_check_constraint(
        "ck_tasks_status",
        "tasks",
        "status IN ('new', 'accepted', 'in_progress', 'done', 'cancelled')",
    )
    op.create_foreign_key(
        "fk_tasks_accepted_by_org_id_organizations",
        "tasks",
        "organizations",
        ["accepted_by_org_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_tasks_accepted_by_user_id_users",
        "tasks",
        "users",
        ["accepted_by_user_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_tasks_accepted_by_user_id_users", "tasks", type_="foreignkey")
    op.drop_constraint("fk_tasks_accepted_by_org_id_organizations", "tasks", type_="foreignkey")
    op.drop_constraint("ck_tasks_status", "tasks", type_="check")
    op.execute(sa.text("UPDATE tasks SET status = 'open' WHERE status = 'new'"))
    op.alter_column(
        "tasks",
        "status",
        existing_type=sa.String(length=32),
        server_default=sa.text("'open'"),
        existing_server_default=sa.text("'new'"),
    )
    op.drop_column("tasks", "accepted_at")
    op.drop_column("tasks", "accepted_by_user_id")
    op.drop_column("tasks", "accepted_by_org_id")

    op.drop_constraint("ck_complaints_status", "complaints", type_="check")
    op.alter_column(
        "complaints",
        "user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.drop_constraint("uq_objects_source_external_id", "objects", type_="unique")
    op.drop_constraint("ck_objects_source", "objects", type_="check")
    op.drop_index(op.f("ix_objects_external_id"), table_name="objects")
    op.drop_column("objects", "source")
    op.drop_column("objects", "external_id")
