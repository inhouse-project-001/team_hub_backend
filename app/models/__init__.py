"""SQLAlchemy models; importing this module registers all tables on ``Base.metadata``."""

from app.models.department import Department
from app.models.designation import Designation
from app.models.join_request import JoinRequest
from app.models.learning_module import LearningModule
from app.models.team import Team
from app.models.team_membership import TeamMembership
from app.models.user import User

__all__ = [
    "Department",
    "Designation",
    "JoinRequest",
    "LearningModule",
    "Team",
    "TeamMembership",
    "User",
]
