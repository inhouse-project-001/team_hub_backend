"""User model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models._base import _ACTIVE_ROW, _ID_TYPE

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.designation import Designation
    from app.models.join_request import JoinRequest
    from app.models.learning_module import LearningModule
    from app.models.team import Team
    from app.models.team_membership import TeamMembership


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('member', 'admin')", name="ck_users_role"),
        CheckConstraint("status IN ('active', 'inactive')", name="ck_users_status"),
        Index(
            "uq_users_employee_id_active",
            "employee_id",
            unique=True,
            sqlite_where=_ACTIVE_ROW,
            postgresql_where=_ACTIVE_ROW,
        ),
        Index(
            "uq_users_email_active",
            "email",
            unique=True,
            sqlite_where=_ACTIVE_ROW,
            postgresql_where=_ACTIVE_ROW,
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    employee_id: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    manager_id: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="SET NULL")
    )
    department_id: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("departments.id", ondelete="SET NULL")
    )
    designation_id: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("designations.id", ondelete="SET NULL")
    )
    about_me: Mapped[str | None] = mapped_column(Text)
    skills: Mapped[str | None] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="member")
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

    manager: Mapped["User | None"] = relationship(
        "User", foreign_keys=[manager_id], remote_side=[id], back_populates="direct_reports"
    )
    direct_reports: Mapped[list["User"]] = relationship(
        "User", foreign_keys=[manager_id], back_populates="manager"
    )
    deleted_by_user: Mapped["User | None"] = relationship(
        "User", foreign_keys=[deleted_by], remote_side=[id], back_populates="deleted_users"
    )
    deleted_users: Mapped[list["User"]] = relationship(
        "User", foreign_keys=[deleted_by], back_populates="deleted_by_user"
    )
    department: Mapped["Department | None"] = relationship(
        "Department", foreign_keys=[department_id], back_populates="users"
    )
    designation: Mapped["Designation | None"] = relationship(
        "Designation", foreign_keys=[designation_id], back_populates="users"
    )
    headed_departments: Mapped[list["Department"]] = relationship(
        "Department", foreign_keys="Department.head_id", back_populates="head"
    )
    teams_led: Mapped[list["Team"]] = relationship(
        "Team", foreign_keys="Team.lead_id", back_populates="lead"
    )
    team_memberships: Mapped[list["TeamMembership"]] = relationship(
        "TeamMembership", foreign_keys="TeamMembership.user_id", back_populates="user"
    )
    join_requests: Mapped[list["JoinRequest"]] = relationship(
        "JoinRequest", foreign_keys="JoinRequest.user_id", back_populates="user"
    )
    decided_join_requests: Mapped[list["JoinRequest"]] = relationship(
        "JoinRequest", foreign_keys="JoinRequest.decided_by", back_populates="decided_by_user"
    )
    created_learning_modules: Mapped[list["LearningModule"]] = relationship(
        "LearningModule",
        foreign_keys="LearningModule.created_by",
        back_populates="created_by_user",
    )
