"""Add reusable groups, invitations and group plan drafts."""

from alembic import op
import sqlalchemy as sa

from app.db.types import UUID

revision = "planner_sqlite_0030"
down_revision = "gallery_delete_sqlite_0029"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "planner_groups",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("invite_token", sa.String(64), unique=True),
    )
    op.create_table(
        "planner_group_members",
        sa.Column("group_id", UUID(as_uuid=True), sa.ForeignKey("planner_groups.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_index("ix_planner_group_members_user_id", "planner_group_members", ["user_id"])
    op.create_table(
        "planner_invitations",
        sa.Column("group_id", UUID(as_uuid=True), sa.ForeignKey("planner_groups.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("recipient_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("sender_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.CheckConstraint("status IN ('pending', 'accepted', 'declined')", name="ck_planner_invitation_status"),
    )
    op.create_index("ix_planner_invitations_recipient_id", "planner_invitations", ["recipient_id"])
    op.create_index("ix_planner_invitations_sender_id", "planner_invitations", ["sender_id"])
    op.create_table(
        "planner_plans",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("group_id", UUID(as_uuid=True), sa.ForeignKey("planner_groups.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(80), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_planner_plans_group_id", "planner_plans", ["group_id"])


def downgrade() -> None:
    op.drop_table("planner_plans")
    op.drop_table("planner_invitations")
    op.drop_table("planner_group_members")
    op.drop_table("planner_groups")
