"""Department model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models._base import _ACTIVE_ROW, _ID_TYPE

if TYPE_CHECKING:
    from app.models.user import User


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (
        CheckConstraint("type IN ('division', 'department')", name="ck_departments_type"),
        CheckConstraint("status IN ('active', 'inactive')", name="ck_departments_status"),
        Index(
            "uq_departments_code_active",
            "code",
            unique=True,
            sqlite_where=_ACTIVE_ROW,
            postgresql_where=_ACTIVE_ROW,
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("departments.id", ondelete="SET NULL")
    )
    head_id: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="SET NULL")
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_by: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    parent: Mapped["Department | None"] = relationship(
        "Department", foreign_keys=[parent_id], remote_side=[id], back_populates="children"
    )
    children: Mapped[list["Department"]] = relationship(
        "Department", foreign_keys=[parent_id], back_populates="parent"
    )
    head: Mapped["User | None"] = relationship(
        "User", foreign_keys=[head_id], back_populates="headed_departments"
    )
    deleted_by_user: Mapped["User | None"] = relationship("User", foreign_keys=[deleted_by])
    users: Mapped[list["User"]] = relationship(
        "User", foreign_keys="User.department_id", back_populates="department"
    )
