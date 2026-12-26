from datetime import date, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.modules.accounts.models import ParentAccount


class CurriculumVersion(Base):
    __tablename__ = "curriculum_versions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(80), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    source_reference: Mapped[str] = mapped_column(Text, nullable=False)


class LearnerProfile(Base):
    __tablename__ = "learner_profiles"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    parent_id: Mapped[UUID] = mapped_column(ForeignKey("parent_accounts.id", ondelete="CASCADE"))
    display_name: Mapped[str] = mapped_column(String(48), nullable=False)
    class_level: Mapped[str] = mapped_column(String(2), nullable=False)
    curriculum_version_id: Mapped[UUID] = mapped_column(ForeignKey("curriculum_versions.id"))
    status: Mapped[str] = mapped_column(String(24), default="pending_consent", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    parent: Mapped["ParentAccount"] = relationship(back_populates="learners")


class ParentConsent(Base):
    __tablename__ = "parent_consents"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    parent_id: Mapped[UUID] = mapped_column(ForeignKey("parent_accounts.id", ondelete="CASCADE"))
    learner_id: Mapped[UUID] = mapped_column(ForeignKey("learner_profiles.id", ondelete="CASCADE"))
    notice_version: Mapped[str] = mapped_column(String(80), nullable=False)
    consent_scope: Mapped[str] = mapped_column(String(80), nullable=False)
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
