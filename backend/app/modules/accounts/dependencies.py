from __future__ import annotations

import hmac
from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import UUID

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import DomainError
from app.database.session import get_db
from app.modules.accounts.models import ParentAccount, ParentSession
from app.modules.accounts.security import digest_secret
from app.modules.learners.service import get_owned_learner as find_owned_learner

if TYPE_CHECKING:
    from app.modules.learners.models import LearnerProfile


@dataclass(frozen=True)
class AuthContext:
    parent: ParentAccount
    session: ParentSession


def get_auth_context(request: Request, db: Session = Depends(get_db)) -> AuthContext:
    secret = request.cookies.get(settings.session_cookie_name)
    if not secret:
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    session = db.scalar(
        select(ParentSession).where(ParentSession.session_hash == digest_secret(secret))
    )
    if session is None or session.revoked_at is not None:
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    from datetime import UTC, datetime

    if session.expires_at <= datetime.now(UTC):
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    parent = db.get(ParentAccount, session.parent_id)
    if parent is None or parent.status != "active":
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        cookie = request.cookies.get(settings.csrf_cookie_name, "")
        header = request.headers.get("x-csrf-token", "")
        if (
            not cookie
            or not hmac.compare_digest(cookie, header)
            or not hmac.compare_digest(digest_secret(cookie), session.csrf_hash)
        ):
            raise DomainError("csrf_failed", "Refresh the page and try again.", 403)
    return AuthContext(parent=parent, session=session)


def get_owned_learner(
    learner_id: UUID,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
) -> LearnerProfile:
    return find_owned_learner(db, auth.parent.id, learner_id)
