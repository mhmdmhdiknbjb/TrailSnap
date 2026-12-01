from uuid import uuid4

from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, String, func

from app.db.base import Base
from app.db.types import UUID


class PlannerGroup(Base):
    __tablename__ = "planner_groups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(80), nullable=False)
    invite_token = Column(String(64), unique=True)


class PlannerGroupMember(Base):
    __tablename__ = "planner_group_members"

    group_id = Column(UUID(as_uuid=True), ForeignKey("planner_groups.id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True)


class PlannerInvitation(Base):
    __tablename__ = "planner_invitations"
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'accepted', 'declined')", name="ck_planner_invitation_status"),
    )

    group_id = Column(UUID(as_uuid=True), ForeignKey("planner_groups.id", ondelete="CASCADE"), primary_key=True)
    recipient_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True)
    sender_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(12), nullable=False, default="pending")


class PlannerPlan(Base):
    __tablename__ = "planner_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    group_id = Column(UUID(as_uuid=True), ForeignKey("planner_groups.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(80), nullable=False)
    status = Column(String(24), nullable=False, default="draft")
    scheduled_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
