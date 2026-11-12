"""Create departments.

Revision ID: rev_0001
Revises:
"""

from alembic import op
import sqlalchemy as sa

revision = "rev_0001"
down_revision = None
branch_labels = None
depends_on = None

ID_TYPE = sa.BigInteger().with_variant(sa.Integer(), "sqlite")
ACTIVE_ROW = sa.text("deleted_at IS NULL")


def upgrade() -> None:
    op.create_table(
        "departments",
        sa.Column("id", ID_TYPE, autoincrement=True, nullable=False),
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
        sa.CheckConstraint(
            "type IN ('division', 'department')", name="ck_departments_type"
        ),
        sa.CheckConstraint("status IN ('active', 'inactive')", name="ck_departments_status"),
        sa.ForeignKeyConstraint(
            ["parent_id"],
            ["departments.id"],
            name=op.f("fk_departments_parent_id_departments"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "uq_departments_code_active",
        "departments",
        ["code"],
        unique=True,
        sqlite_where=ACTIVE_ROW,
        postgresql_where=ACTIVE_ROW,
    )


def downgrade() -> None:
    op.drop_index("uq_departments_code_active", table_name="departments")
    op.drop_table("departments")
