"""Create Phase 1 foundation schema.

Revision ID: 0001_phase1_foundation
Revises:
"""

from collections.abc import Sequence
from datetime import date

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_phase1_foundation"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "parent_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("email_verified_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index(
        "uq_parent_accounts_email_ci", "parent_accounts", [sa.text("lower(email)")], unique=True
    )
    op.create_table(
        "curriculum_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("jurisdiction", sa.String(80), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("source_reference", sa.Text(), nullable=False),
    )
    op.create_table(
        "learner_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "parent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("parent_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("display_name", sa.String(48), nullable=False),
        sa.Column("class_level", sa.String(2), nullable=False),
        sa.Column(
            "curriculum_version_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("curriculum_versions.id"),
            nullable=False,
        ),
        sa.Column("status", sa.String(24), nullable=False, server_default="pending_consent"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_learner_profiles_parent_id", "learner_profiles", ["parent_id"])
    op.create_table(
        "parent_consents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "parent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("parent_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "learner_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("learner_profiles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("notice_version", sa.String(80), nullable=False),
        sa.Column("consent_scope", sa.String(80), nullable=False),
        sa.Column(
            "granted_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("withdrawn_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_parent_consents_learner_id", "parent_consents", ["learner_id"])
    op.create_table(
        "auth_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "parent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("parent_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("purpose", sa.String(32), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "parent_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "parent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("parent_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("session_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("csrf_hash", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "audit_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("actor_type", sa.String(24), nullable=False),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("resource_type", sa.String(48), nullable=False),
        sa.Column("resource_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "metadata", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    curriculum = sa.table(
        "curriculum_versions",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("name", sa.String()),
        sa.column("jurisdiction", sa.String()),
        sa.column("effective_from", sa.Date()),
        sa.column("status", sa.String()),
        sa.column("source_reference", sa.Text()),
    )
    op.bulk_insert(
        curriculum,
        [
            {
                "id": "00000000-0000-4000-8000-000000000001",
                "name": "Nigeria Primary Mathematics (draft, unreviewed)",
                "jurisdiction": "Nigeria",
                "effective_from": date(2026, 1, 1),
                "status": "draft_unreviewed",
                "source_reference": "Draft foundation record; curriculum mapping not reviewed.",
            }
        ],
    )


def downgrade() -> None:
    op.drop_table("audit_events")
    op.drop_table("parent_sessions")
    op.drop_table("auth_tokens")
    op.drop_index("ix_parent_consents_learner_id", table_name="parent_consents")
    op.drop_table("parent_consents")
    op.drop_index("ix_learner_profiles_parent_id", table_name="learner_profiles")
    op.drop_table("learner_profiles")
    op.drop_table("curriculum_versions")
    op.drop_index("uq_parent_accounts_email_ci", table_name="parent_accounts")
    op.drop_table("parent_accounts")
