from secrets import token_urlsafe
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import case, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models.planner import PlannerGroup, PlannerGroupMember, PlannerInvitation, PlannerPlan
from app.db.models.user import User
from app.dependencies import BaseResponse, get_db
from app.schemas.planner_dashboard import (
    PlannerDashboard, PlannerGroupInput, PlannerGroupSummary, PlannerIncomingInvite,
    PlannerInviteAnswer, PlannerInviteLink, PlannerInvitePreview, PlannerInvitedAccount,
    PlannerPlanInput, PlannerPlanSummary, PlannerPublicUser,
)

router = APIRouter(prefix="/planner", tags=["Planner"])
Database = Annotated[Session, Depends(get_db)]
InviteToken = Annotated[str, Query(min_length=43, max_length=43, pattern=r"^[A-Za-z0-9_-]+$")]


def active_account(user: Annotated[User, Depends(get_current_user)]) -> User:
    if not user.is_active:
        raise HTTPException(401, "Inactive account")
    return user


Account = Annotated[User, Depends(active_account)]


def public_user(user: User) -> PlannerPublicUser:
    return PlannerPublicUser(username=user.username, display_name=user.nickname or user.username)


def require_group(db: Session, group_id: UUID, user_id: UUID) -> PlannerGroup:
    group = db.scalar(
        select(PlannerGroup).join(PlannerGroupMember).where(
            PlannerGroup.id == group_id, PlannerGroupMember.user_id == user_id,
        )
    )
    if group is None:
        raise HTTPException(404, "Group not found")
    return group


def link_group(db: Session, token: str) -> PlannerGroup:
    group = db.scalar(select(PlannerGroup).where(PlannerGroup.invite_token == token))
    if group is None:
        raise HTTPException(404, "Invitation link not found")
    return group


def add_member(db: Session, group_id: UUID, user_id: UUID) -> None:
    insert = sqlite_insert if db.bind.dialect.name == "sqlite" else pg_insert
    db.execute(
        insert(PlannerGroupMember).values(group_id=group_id, user_id=user_id)
        .on_conflict_do_nothing(index_elements=["group_id", "user_id"])
    )


def plan_summary(plan: PlannerPlan, group: PlannerGroup) -> PlannerPlanSummary:
    return PlannerPlanSummary(
        id=plan.id, group_id=group.id, group_name=group.name, title=plan.title,
        status=plan.status, scheduled_at=plan.scheduled_at,
    )


@router.get("/dashboard", response_model=BaseResponse[PlannerDashboard])
def dashboard(db: Database, user: Account):
    memberships = select(PlannerGroupMember.group_id).where(PlannerGroupMember.user_id == user.id)
    group_rows = db.execute(
        select(PlannerGroup.id, PlannerGroup.name, func.count(PlannerGroupMember.user_id))
        .join(PlannerGroupMember).where(PlannerGroup.id.in_(memberships))
        .group_by(PlannerGroup.id, PlannerGroup.name).order_by(PlannerGroup.name, PlannerGroup.id)
    )
    groups = [PlannerGroupSummary(id=id_, name=name, member_count=count) for id_, name, count in group_rows]
    invitations = [
        PlannerIncomingInvite(group_id=group.id, group_name=group.name, sender_name=public_user(sender).display_name)
        for group, sender in db.execute(
            select(PlannerGroup, User).select_from(PlannerInvitation)
            .join(PlannerGroup, PlannerInvitation.group_id == PlannerGroup.id)
            .join(User, PlannerInvitation.sender_id == User.id)
            .where(PlannerInvitation.recipient_id == user.id, PlannerInvitation.status == "pending")
            .order_by(PlannerGroup.name, PlannerGroup.id)
        )
    ]
    upcoming = PlannerPlan.scheduled_at >= func.now()
    plans = [
        plan_summary(plan, group)
        for plan, group in db.execute(
            select(PlannerPlan, PlannerGroup).join(PlannerGroup)
            .where(PlannerPlan.group_id.in_(memberships))
            .order_by(
                case((upcoming, 0), (PlannerPlan.status == "draft", 1), else_=2),
                case((upcoming, PlannerPlan.scheduled_at)).asc(),
                PlannerPlan.created_at.desc(), PlannerPlan.id,
            )
        )
    ]
    return BaseResponse.success(PlannerDashboard(me=public_user(user), groups=groups, invitations=invitations, plans=plans))


@router.post("/groups", response_model=BaseResponse[PlannerGroupSummary], status_code=201)
def create_group(payload: PlannerGroupInput, db: Database, user: Account):
    group = PlannerGroup(name=payload.name)
    db.add(group)
    db.flush()
    db.add(PlannerGroupMember(group_id=group.id, user_id=user.id))
    result = PlannerGroupSummary(id=group.id, name=group.name, member_count=1)
    db.commit()
    return BaseResponse.success(result)


@router.get("/groups/{group_id}/members", response_model=BaseResponse[list[PlannerPublicUser]])
def group_members(group_id: UUID, db: Database, user: Account):
    require_group(db, group_id, user.id)
    members = db.scalars(
        select(User).join(PlannerGroupMember).where(PlannerGroupMember.group_id == group_id)
        .order_by(User.nickname, User.username)
    )
    return BaseResponse.success([public_user(member) for member in members])


def find_account(db: Session, username: str) -> User:
    account = db.scalar(select(User).where(User.username == username, User.is_active.is_(True)))
    if account is None:
        raise HTTPException(404, "Account not found")
    return account


@router.get("/accounts", response_model=BaseResponse[PlannerPublicUser])
def search_account(db: Database, user: Account, username: Annotated[str, Query(min_length=1, max_length=120)]):
    return BaseResponse.success(public_user(find_account(db, username.strip())))


@router.post("/groups/{group_id}/invitations", response_model=BaseResponse[bool])
def send_invitation(group_id: UUID, payload: PlannerInvitedAccount, db: Database, user: Account):
    require_group(db, group_id, user.id)
    recipient_id = find_account(db, payload.username).id
    if db.get(PlannerGroupMember, (group_id, recipient_id)):
        raise HTTPException(409, "Account is already a member")
    insert = sqlite_insert if db.bind.dialect.name == "sqlite" else pg_insert
    db.execute(
        insert(PlannerInvitation).values(group_id=group_id, recipient_id=recipient_id, sender_id=user.id, status="pending")
        .on_conflict_do_update(
            index_elements=["group_id", "recipient_id"],
            set_={"sender_id": user.id, "status": "pending"},
            where=PlannerInvitation.status == "declined",
        )
    )
    # A link can have been accepted while this invitation was being written.
    if db.get(PlannerGroupMember, (group_id, recipient_id)):
        db.execute(update(PlannerInvitation).where(
            PlannerInvitation.group_id == group_id, PlannerInvitation.recipient_id == recipient_id,
        ).values(status="accepted"))
    db.commit()
    return BaseResponse.success(True)


@router.post("/invitations/{group_id}/answer", response_model=BaseResponse[bool])
def answer_invitation(group_id: UUID, payload: PlannerInviteAnswer, db: Database, user: Account):
    invitation_key = (PlannerInvitation.group_id == group_id, PlannerInvitation.recipient_id == user.id)
    updated = db.execute(
        update(PlannerInvitation).where(*invitation_key, PlannerInvitation.status == "pending")
        .values(status=payload.decision)
    )
    if not updated.rowcount:
        current = db.scalar(select(PlannerInvitation.status).where(*invitation_key))
        if current is None:
            raise HTTPException(404, "Invitation not found")
        if current != payload.decision:
            raise HTTPException(409, "Invitation already answered")
    if payload.decision == "accepted":
        add_member(db, group_id, user.id)
    db.commit()
    return BaseResponse.success(True)


@router.post("/groups/{group_id}/invite-link", response_model=BaseResponse[PlannerInviteLink])
def create_invite_link(group_id: UUID, db: Database, user: Account):
    require_group(db, group_id, user.id)
    db.execute(
        update(PlannerGroup).where(PlannerGroup.id == group_id, PlannerGroup.invite_token.is_(None))
        .values(invite_token=token_urlsafe(32))
    )
    token = db.scalar(select(PlannerGroup.invite_token).where(PlannerGroup.id == group_id))
    db.commit()
    return BaseResponse.success(PlannerInviteLink(path=f"/invite?token={token}"))


@router.get("/invite-link", response_model=BaseResponse[PlannerInvitePreview])
def preview_invite_link(token: InviteToken, db: Database):
    return BaseResponse.success(PlannerInvitePreview(group_name=link_group(db, token).name))


@router.post("/invite-link", response_model=BaseResponse[bool])
def accept_invite_link(token: InviteToken, db: Database, user: Account):
    group = link_group(db, token)
    db.execute(update(PlannerInvitation).where(
        PlannerInvitation.group_id == group.id, PlannerInvitation.recipient_id == user.id,
    ).values(status="accepted"))
    add_member(db, group.id, user.id)
    db.commit()
    return BaseResponse.success(True)


@router.post("/plans", response_model=BaseResponse[PlannerPlanSummary], status_code=201)
def create_plan(payload: PlannerPlanInput, db: Database, user: Account):
    group = require_group(db, payload.group_id, user.id)
    plan = PlannerPlan(group_id=group.id, title=payload.title or "برنامهٔ جدید", status="draft")
    db.add(plan)
    db.flush()
    result = plan_summary(plan, group)
    db.commit()
    return BaseResponse.success(result)


@router.get("/plans/{plan_id}", response_model=BaseResponse[PlannerPlanSummary])
def view_plan(plan_id: UUID, db: Database, user: Account):
    row = db.execute(
        select(PlannerPlan, PlannerGroup).join(PlannerGroup).join(PlannerGroupMember)
        .where(PlannerPlan.id == plan_id, PlannerGroupMember.user_id == user.id)
    ).one_or_none()
    if row is None:
        raise HTTPException(404, "Plan not found")
    return BaseResponse.success(plan_summary(*row))
