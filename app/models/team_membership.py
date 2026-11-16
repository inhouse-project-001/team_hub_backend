"""Team membership model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models._base import _ACTIVE_ROW, _ID_TYPE

if TYPE_CHECKING:
    from app.models.team import Team
    from app.models.user import User


class TeamMembership(Base):
    __tablename__ = "team_memberships"
    __table_args__ = (
        Index(
            "uq_team_memberships_active_user_team",
            "user_id",
            "team_id",
            unique=True,
            sqlite_where=_ACTIVE_ROW,
            postgresql_where=_ACTIVE_ROW,
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    team_id: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
    )
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_by: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="SET NULL")
    )

    user: Mapped["User"] = relationship(
        "User", foreign_keys=[user_id], back_populates="team_memberships"
    )
    team: Mapped["Team"] = relationship("Team", back_populates="memberships")
    deleted_by_user: Mapped["User | None"] = relationship("User", foreign_keys=[deleted_by])
