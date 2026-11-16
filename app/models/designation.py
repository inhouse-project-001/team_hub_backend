"""Designation model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models._base import _ID_TYPE

if TYPE_CHECKING:
    from app.models.user import User


class Designation(Base):
    __tablename__ = "designations"
    __table_args__ = (
        CheckConstraint(
            "level IS NULL OR level IN ('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8')",
            name="ck_designations_level",
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    job_family: Mapped[str | None] = mapped_column(String(255))
    level: Mapped[str | None] = mapped_column(String(2))
    description: Mapped[str | None] = mapped_column(Text)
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

    deleted_by_user: Mapped["User | None"] = relationship("User", foreign_keys=[deleted_by])
    users: Mapped[list["User"]] = relationship(
        "User", foreign_keys="User.designation_id", back_populates="designation"
    )
