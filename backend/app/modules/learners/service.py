from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import DomainError
from app.modules.audit.service import record_event
from app.modules.learners.models import CurriculumVersion, LearnerProfile, ParentConsent
from app.modules.learners.schemas import ConsentCreate, LearnerCreate, LearnerUpdate


def get_owned_learner(db: Session, parent_id: UUID, learner_id: UUID) -> LearnerProfile:
    learner = db.scalar(
        select(LearnerProfile).where(
            LearnerProfile.id == learner_id,
            LearnerProfile.parent_id == parent_id,
        )
    )
    if learner is None:
        raise DomainError("not_found", "Learner not found.", 404)
    return learner


def list_learners(db: Session, parent_id: UUID) -> list[LearnerProfile]:
    return list(db.scalars(select(LearnerProfile).where(LearnerProfile.parent_id == parent_id)))


def create_learner(db: Session, parent_id: UUID, payload: LearnerCreate) -> LearnerProfile:
    curriculum = db.scalar(
        select(CurriculumVersion).where(CurriculumVersion.status == "draft_unreviewed").limit(1)
    )
    if curriculum is None:
        raise DomainError("curriculum_unavailable", "No curriculum is available.", 503)
    learner = LearnerProfile(
        parent_id=parent_id,
        display_name=payload.display_name.strip(),
        class_level=payload.class_level,
        curriculum_version_id=curriculum.id,
        status="pending_consent",
    )
    db.add(learner)
    db.flush()
    record_event(
        db,
        actor_id=parent_id,
        action="learner_create",
        resource_type="learner",
        resource_id=learner.id,
    )
    db.commit()
    db.refresh(learner)
    return learner


def update_learner(
    db: Session, learner: LearnerProfile, parent_id: UUID, payload: LearnerUpdate
) -> LearnerProfile:
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise DomainError("empty_update", "Provide at least one field to update.", 422)
    for key, value in changes.items():
        if value is not None:
            setattr(learner, key, value.strip() if key == "display_name" else value)
    record_event(
        db,
        actor_id=parent_id,
        action="learner_update",
        resource_type="learner",
        resource_id=learner.id,
    )
    db.commit()
    db.refresh(learner)
    return learner


def deactivate_learner(db: Session, learner: LearnerProfile, parent_id: UUID) -> LearnerProfile:
    learner.status = "deactivated"
    record_event(
        db,
        actor_id=parent_id,
        action="learner_deactivate",
        resource_type="learner",
        resource_id=learner.id,
    )
    db.commit()
    db.refresh(learner)
    return learner


def list_consents(db: Session, learner_id: UUID) -> list[ParentConsent]:
    return list(db.scalars(select(ParentConsent).where(ParentConsent.learner_id == learner_id)))


def grant_consent(
    db: Session,
    learner: LearnerProfile,
    parent_id: UUID,
    payload: ConsentCreate,
) -> ParentConsent:
    if learner.status == "deactivated":
        raise DomainError(
            "learner_deactivated", "A deactivated learner cannot receive consent.", 409
        )
    consent = ParentConsent(
        parent_id=parent_id,
        learner_id=learner.id,
        notice_version=settings.consent_notice_version,
        consent_scope=payload.consent_scope,
    )
    db.add(consent)
    learner.status = "active"
    db.flush()
    record_event(
        db,
        actor_id=parent_id,
        action="consent_grant",
        resource_type="consent",
        resource_id=consent.id,
    )
    db.commit()
    db.refresh(consent)
    return consent


def withdraw_consent(db: Session, learner: LearnerProfile, parent_id: UUID) -> None:
    active = list(
        db.scalars(
            select(ParentConsent).where(
                ParentConsent.learner_id == learner.id,
                ParentConsent.withdrawn_at.is_(None),
            )
        )
    )
    now = datetime.now(UTC)
    for consent in active:
        consent.withdrawn_at = now
        record_event(
            db,
            actor_id=parent_id,
            action="consent_withdraw",
            resource_type="consent",
            resource_id=consent.id,
        )
    if learner.status != "deactivated":
        learner.status = "pending_consent"
    db.commit()
