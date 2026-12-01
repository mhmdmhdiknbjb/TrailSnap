from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PlannerGroupInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)


class PlannerGroupSummary(BaseModel):
    id: UUID
    name: str
    member_count: int


class PlannerPublicUser(BaseModel):
    username: str
    display_name: str


class PlannerInvitedAccount(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=1, max_length=120)


class PlannerIncomingInvite(BaseModel):
    group_id: UUID
    group_name: str
    sender_name: str


class PlannerInviteAnswer(BaseModel):
    decision: Literal["accepted", "declined"]


class PlannerInviteLink(BaseModel):
    path: str


class PlannerInvitePreview(BaseModel):
    group_name: str


class PlannerPlanInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    group_id: UUID
    title: str = Field(default="", max_length=80)


class PlannerPlanSummary(BaseModel):
    id: UUID
    group_id: UUID
    group_name: str
    title: str
    status: str
    scheduled_at: datetime | None


class PlannerDashboard(BaseModel):
    me: PlannerPublicUser
    groups: list[PlannerGroupSummary]
    invitations: list[PlannerIncomingInvite]
    plans: list[PlannerPlanSummary]
