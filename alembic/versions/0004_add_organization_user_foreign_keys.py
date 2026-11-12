"""Add user references to departments and designations.

Revision ID: rev_0004
Revises: rev_0003
"""

from alembic import op
import sqlalchemy as sa

revision = "rev_0004"
down_revision = "rev_0003"
branch_labels = None
depends_on = None

ID_TYPE = sa.BigInteger().with_variant(sa.Integer(), "sqlite")
metadata = sa.MetaData()
departments = sa.Table(
    "departments",
    metadata,
    sa.Column("id", ID_TYPE, nullable=False),
    sa.Column("code", sa.String(length=50), nullable=False),
    sa.Column("name", sa.String(length=255), nullable=False),
    sa.Column("type", sa.String(length=20), nullable=False),
    sa.Column("parent_id", ID_TYPE, nullable=True),
    sa.Column("head_id", ID_TYPE, nullable=True),
    sa.Column("status", sa.String(length=20), nullable=False),
    sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    sa.Column("deleted_by", ID_TYPE, nullable=True),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("CURRENT_TIMESTAMP"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("CURRENT_TIMESTAMP"),
        nullable=False,
    ),
    sa.CheckConstraint("type IN ('division', 'department')", name="ck_departments_type"),
    sa.CheckConstraint("status IN ('active', 'inactive')", name="ck_departments_status"),
    sa.ForeignKeyConstraint(
        ["parent_id"],
        ["departments.id"],
        name="fk_departments_parent_id_departments",
        ondelete="SET NULL",
    ),
    sa.PrimaryKeyConstraint("id"),
)
sa.Index(
    "uq_departments_code_active",
    departments.c.code,
    unique=True,
    sqlite_where=sa.text("deleted_at IS NULL"),
    postgresql_where=sa.text("deleted_at IS NULL"),
)
departments_after_metadata = sa.MetaData()
departments_with_user_fks = departments.to_metadata(departments_after_metadata)
departments_with_user_fks.append_constraint(
    sa.ForeignKeyConstraint(
        ["head_id"],
        ["users.id"],
        name="fk_departments_head_id_users",
        ondelete="SET NULL",
    )
)
departments_with_user_fks.append_constraint(
    sa.ForeignKeyConstraint(
        ["deleted_by"],
        ["users.id"],
        name="fk_departments_deleted_by_users",
        ondelete="SET NULL",
    )
)

designations = sa.Table(
    "designations",
    metadata,
    sa.Column("id", ID_TYPE, nullable=False),
    sa.Column("title", sa.String(length=255), nullable=False),
    sa.Column("job_family", sa.String(length=255), nullable=True),
    sa.Column("level", sa.String(length=2), nullable=True),
    sa.Column("description", sa.Text(), nullable=True),
    sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    sa.Column("deleted_by", ID_TYPE, nullable=True),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("CURRENT_TIMESTAMP"),
        nullable=False,
    ),
    sa.Column(
        "updated_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("CURRENT_TIMESTAMP"),
        nullable=False,
    ),
    sa.CheckConstraint(
        "level IS NULL OR level IN ('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8')",
        name="ck_designations_level",
    ),
    sa.PrimaryKeyConstraint("id"),
)
designations_after_metadata = sa.MetaData()
designations_with_user_fk = designations.to_metadata(designations_after_metadata)
designations_with_user_fk.append_constraint(
    sa.ForeignKeyConstraint(
        ["deleted_by"],
        ["users.id"],
        name="fk_designations_deleted_by_users",
        ondelete="SET NULL",
    )
)


def upgrade() -> None:
    with op.batch_alter_table("departments", copy_from=departments) as batch_op:
        batch_op.create_foreign_key(
            op.f("fk_departments_head_id_users"),
            "users",
            ["head_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_foreign_key(
            op.f("fk_departments_deleted_by_users"),
            "users",
            ["deleted_by"],
            ["id"],
            ondelete="SET NULL",
        )

    with op.batch_alter_table("designations", copy_from=designations) as batch_op:
        batch_op.create_foreign_key(
            op.f("fk_designations_deleted_by_users"),
            "users",
            ["deleted_by"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    with op.batch_alter_table("designations", copy_from=designations_with_user_fk) as batch_op:
        batch_op.drop_constraint(
            op.f("fk_designations_deleted_by_users"), type_="foreignkey"
        )

    with op.batch_alter_table(
        "departments", copy_from=departments_with_user_fks
    ) as batch_op:
        batch_op.drop_constraint(op.f("fk_departments_deleted_by_users"), type_="foreignkey")
        batch_op.drop_constraint(op.f("fk_departments_head_id_users"), type_="foreignkey")
