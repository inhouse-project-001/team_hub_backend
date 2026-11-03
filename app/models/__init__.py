"""SQLAlchemy models and relationships for the organization directory."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

_ID_TYPE = BigInteger().with_variant(Integer, "sqlite")
_ACTIVE_ROW = text("deleted_at IS NULL")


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

    manager: Mapped[User | None] = relationship(
        "User", foreign_keys=[manager_id], remote_side=[id], back_populates="direct_reports"
    )
    direct_reports: Mapped[list[User]] = relationship(
        "User", foreign_keys=[manager_id], back_populates="manager"
    )
    deleted_by_user: Mapped[User | None] = relationship(
        "User", foreign_keys=[deleted_by], remote_side=[id], back_populates="deleted_users"
    )
    deleted_users: Mapped[list[User]] = relationship(
        "User", foreign_keys=[deleted_by], back_populates="deleted_by_user"
    )
    department: Mapped[Department | None] = relationship(
        "Department", foreign_keys=[department_id], back_populates="users"
    )
    designation: Mapped[Designation | None] = relationship(
        "Designation", foreign_keys=[designation_id], back_populates="users"
    )
    headed_departments: Mapped[list[Department]] = relationship(
        "Department", foreign_keys="Department.head_id", back_populates="head"
    )
    teams_led: Mapped[list[Team]] = relationship(
        "Team", foreign_keys="Team.lead_id", back_populates="lead"
    )
    team_memberships: Mapped[list[TeamMembership]] = relationship(
        "TeamMembership", foreign_keys="TeamMembership.user_id", back_populates="user"
    )
    join_requests: Mapped[list[JoinRequest]] = relationship(
        "JoinRequest", foreign_keys="JoinRequest.user_id", back_populates="user"
    )
    decided_join_requests: Mapped[list[JoinRequest]] = relationship(
        "JoinRequest", foreign_keys="JoinRequest.decided_by", back_populates="decided_by_user"
    )
    created_learning_modules: Mapped[list[LearningModule]] = relationship(
        "LearningModule",
        foreign_keys="LearningModule.created_by",
        back_populates="created_by_user",
    )


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (
        CheckConstraint(
            "type IN ('division', 'department')", name="ck_departments_type"
        ),
        CheckConstraint(
            "status IN ('active', 'inactive')", name="ck_departments_status"
        ),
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

    parent: Mapped[Department | None] = relationship(
        "Department", foreign_keys=[parent_id], remote_side=[id], back_populates="children"
    )
    children: Mapped[list[Department]] = relationship(
        "Department", foreign_keys=[parent_id], back_populates="parent"
    )
    head: Mapped[User | None] = relationship(
        "User", foreign_keys=[head_id], back_populates="headed_departments"
    )
    deleted_by_user: Mapped[User | None] = relationship(
        "User", foreign_keys=[deleted_by]
    )
    users: Mapped[list[User]] = relationship(
        "User", foreign_keys="User.department_id", back_populates="department"
    )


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

    deleted_by_user: Mapped[User | None] = relationship("User", foreign_keys=[deleted_by])
    users: Mapped[list[User]] = relationship(
        "User", foreign_keys="User.designation_id", back_populates="designation"
    )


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

    lead: Mapped[User] = relationship(
        "User", foreign_keys=[lead_id], back_populates="teams_led"
    )
    deleted_by_user: Mapped[User | None] = relationship("User", foreign_keys=[deleted_by])
    memberships: Mapped[list[TeamMembership]] = relationship(
        "TeamMembership", back_populates="team"
    )
    join_requests: Mapped[list[JoinRequest]] = relationship(
        "JoinRequest", back_populates="team"
    )
    learning_modules: Mapped[list[LearningModule]] = relationship(
        "LearningModule", back_populates="team"
    )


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

    user: Mapped[User] = relationship(
        "User", foreign_keys=[user_id], back_populates="team_memberships"
    )
    team: Mapped[Team] = relationship("Team", back_populates="memberships")
    deleted_by_user: Mapped[User | None] = relationship(
        "User", foreign_keys=[deleted_by]
    )


class JoinRequest(Base):
    __tablename__ = "join_requests"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected', 'cancelled')",
            name="ck_join_requests_status",
        ),
        Index(
            "uq_join_requests_pending_user_team",
            "user_id",
            "team_id",
            unique=True,
            sqlite_where=text("status = 'pending'"),
            postgresql_where=text("status = 'pending'"),
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    team_id: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    decided_by: Mapped[int | None] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="SET NULL")
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(
        "User", foreign_keys=[user_id], back_populates="join_requests"
    )
    team: Mapped[Team] = relationship("Team", back_populates="join_requests")
    decided_by_user: Mapped[User | None] = relationship(
        "User", foreign_keys=[decided_by], back_populates="decided_join_requests"
    )


class LearningModule(Base):
    __tablename__ = "learning_modules"
    __table_args__ = (
        CheckConstraint(
            "type IN ('video', 'article', 'doc', 'course')",
            name="ck_learning_modules_type",
        ),
    )

    id: Mapped[int] = mapped_column(_ID_TYPE, primary_key=True, autoincrement=True)
    team_id: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_by: Mapped[int] = mapped_column(
        _ID_TYPE, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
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

    team: Mapped[Team] = relationship("Team", back_populates="learning_modules")
    created_by_user: Mapped[User] = relationship(
        "User", foreign_keys=[created_by], back_populates="created_learning_modules"
    )
    deleted_by_user: Mapped[User | None] = relationship(
        "User", foreign_keys=[deleted_by]
    )


__all__ = [
    "Base",
    "Department",
    "Designation",
    "JoinRequest",
    "LearningModule",
    "Team",
    "TeamMembership",
    "User",
]
