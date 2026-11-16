"""Team model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models._base import _ACTIVE_ROW, _ID_TYPE

if TYPE_CHECKING:
    from app.models.join_request import JoinRequest
    from app.models.learning_module import LearningModule
    from app.models.team_membership import TeamMembership
    from app.models.user import User


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'archived')", name="ck_teams_status"),
        Index(
            "uq_teams_name_active",
            "name",
            unique=True,
            sqlite_where=_ACTIVE_ROW,
            postgresql_where=_ACTIVE_ROW,
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    domain: Mapped[str | None] = mapped_column(String(255))
    lead_id: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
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

    lead: Mapped["User"] = relationship("User", foreign_keys=[lead_id], back_populates="teams_led")
    deleted_by_user: Mapped["User | None"] = relationship("User", foreign_keys=[deleted_by])
    memberships: Mapped[list["TeamMembership"]] = relationship(
        "TeamMembership", back_populates="team"
    )
    join_requests: Mapped[list["JoinRequest"]] = relationship(
        "JoinRequest", back_populates="team"
    )
    learning_modules: Mapped[list["LearningModule"]] = relationship(
        "LearningModule", back_populates="team"
    )
