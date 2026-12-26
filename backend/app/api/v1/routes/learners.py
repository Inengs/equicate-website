from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.accounts.dependencies import AuthContext, get_auth_context, get_owned_learner
from app.modules.learners import service
from app.modules.learners.models import LearnerProfile, ParentConsent
from app.modules.learners.schemas import (
    ConsentCreate,
    ConsentView,
    LearnerCreate,
    LearnerUpdate,
    LearnerView,
)

router = APIRouter()


@router.get("", response_model=list[LearnerView])
def list_learners(
    auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)
) -> list[LearnerProfile]:
    return service.list_learners(db, auth.parent.id)


@router.post("", response_model=LearnerView, status_code=201)
def create_learner(
    payload: LearnerCreate,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> LearnerProfile:
    return service.create_learner(db, auth.parent.id, payload)


@router.get("/{learner_id}", response_model=LearnerView)
def get_learner(learner: LearnerProfile = Depends(get_owned_learner)) -> LearnerProfile:
    return learner


@router.patch("/{learner_id}", response_model=LearnerView)
def update_learner(
    payload: LearnerUpdate,
    learner: LearnerProfile = Depends(get_owned_learner),
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> LearnerProfile:
    return service.update_learner(db, learner, auth.parent.id, payload)


@router.post("/{learner_id}/deactivate", response_model=LearnerView)
def deactivate_learner(
    learner: LearnerProfile = Depends(get_owned_learner),
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> LearnerProfile:
    return service.deactivate_learner(db, learner, auth.parent.id)


@router.get("/{learner_id}/consents", response_model=list[ConsentView])
def list_consents(
    learner: LearnerProfile = Depends(get_owned_learner), db: Session = Depends(get_db)
) -> list[ParentConsent]:
    return service.list_consents(db, learner.id)


@router.post("/{learner_id}/consents", response_model=ConsentView, status_code=201)
def grant_consent(
    payload: ConsentCreate,
    learner: LearnerProfile = Depends(get_owned_learner),
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> ParentConsent:
    return service.grant_consent(db, learner, auth.parent.id, payload)


@router.post("/{learner_id}/consents/withdraw", status_code=204)
def withdraw_consent(
    learner: LearnerProfile = Depends(get_owned_learner),
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> Response:
    service.withdraw_consent(db, learner, auth.parent.id)
    return Response(status_code=204)
