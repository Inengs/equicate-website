from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import DomainError
from app.modules.accounts.email import email_sender
from app.modules.accounts.models import AuthToken, ParentAccount, ParentSession
from app.modules.accounts.schemas import RegisterRequest
from app.modules.accounts.security import (
    digest_secret,
    expires_in,
    hash_password,
    new_secret,
    verify_password,
)
from app.modules.audit.service import record_event


def _issue_token(db: Session, parent: ParentAccount, purpose: str, hours: int) -> str:
    token = new_secret()
    db.add(
        AuthToken(
            parent_id=parent.id,
            token_hash=digest_secret(token),
            purpose=purpose,
            expires_at=expires_in(hours),
        )
    )
    email_sender.send_action_link(parent.email, purpose, token)
    return token


def register(db: Session, payload: RegisterRequest) -> ParentAccount:
    email = str(payload.email).strip().casefold()
    parent = ParentAccount(email=email, password_hash=hash_password(payload.password))
    db.add(parent)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise DomainError(
            "email_unavailable", "An account with this email already exists.", 409
        ) from exc
    _issue_token(db, parent, "verify_email", 24)
    record_event(
        db, actor_id=parent.id, action="register", resource_type="parent", resource_id=parent.id
    )
    db.commit()
    db.refresh(parent)
    return parent


def consume_token(db: Session, token: str, purpose: str) -> tuple[ParentAccount, AuthToken]:
    token_row = db.scalar(
        select(AuthToken).where(AuthToken.token_hash == digest_secret(token)).with_for_update()
    )
    now = datetime.now(UTC)
    if (
        token_row is None
        or token_row.purpose != purpose
        or token_row.used_at is not None
        or token_row.expires_at <= now
    ):
        raise DomainError("invalid_token", "This link is invalid or has expired.", 400)
    parent = db.get(ParentAccount, token_row.parent_id)
    if parent is None:
        raise DomainError("invalid_token", "This link is invalid or has expired.", 400)
    token_row.used_at = now
    return parent, token_row


def verify_email(db: Session, token: str) -> ParentAccount:
    parent, _ = consume_token(db, token, "verify_email")
    parent.email_verified_at = datetime.now(UTC)
    record_event(
        db,
        actor_id=parent.id,
        action="email_verified",
        resource_type="parent",
        resource_id=parent.id,
    )
    db.commit()
    return parent


def login(db: Session, email: str, password: str) -> tuple[ParentAccount, str, str, datetime]:
    parent = db.scalar(select(ParentAccount).where(ParentAccount.email == email.strip().casefold()))
    if parent is None or not verify_password(parent.password_hash, password):
        raise DomainError("invalid_credentials", "Email or password is incorrect.", 401)
    if parent.status != "active" or parent.email_verified_at is None:
        raise DomainError("verification_required", "Verify your email before signing in.", 403)
    session_secret = new_secret()
    csrf_secret = new_secret()
    expires_at = expires_in(settings.session_hours)
    db.add(
        ParentSession(
            parent_id=parent.id,
            session_hash=digest_secret(session_secret),
            csrf_hash=digest_secret(csrf_secret),
            expires_at=expires_at,
        )
    )
    record_event(
        db, actor_id=parent.id, action="login", resource_type="parent", resource_id=parent.id
    )
    db.commit()
    return parent, session_secret, csrf_secret, expires_at


def get_parent_for_session(db: Session, secret: str | None) -> tuple[ParentAccount, ParentSession]:
    if not secret:
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    session = db.scalar(
        select(ParentSession).where(ParentSession.session_hash == digest_secret(secret))
    )
    if session is None or session.revoked_at is not None or session.expires_at <= datetime.now(UTC):
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    parent = db.get(ParentAccount, session.parent_id)
    if parent is None or parent.status != "active":
        raise DomainError("authentication_required", "Sign in to continue.", 401)
    return parent, session


def request_password_reset(db: Session, email: str) -> None:
    parent = db.scalar(select(ParentAccount).where(ParentAccount.email == email.strip().casefold()))
    if parent is not None and parent.status == "active":
        _issue_token(db, parent, "reset_password", 1)
    db.commit()


def reset_password(db: Session, token: str, new_password: str) -> None:
    parent, _ = consume_token(db, token, "reset_password")
    parent.password_hash = hash_password(new_password)
    record_event(
        db,
        actor_id=parent.id,
        action="password_reset",
        resource_type="parent",
        resource_id=parent.id,
    )
    db.query(ParentSession).filter(
        ParentSession.parent_id == parent.id, ParentSession.revoked_at.is_(None)
    ).update({ParentSession.revoked_at: datetime.now(UTC)})
    db.commit()


def logout(db: Session, parent: ParentAccount, session: ParentSession) -> None:
    session.revoked_at = datetime.now(UTC)
    record_event(
        db, actor_id=parent.id, action="logout", resource_type="parent", resource_id=parent.id
    )
    db.commit()


def session_owner(db: Session, parent_id: UUID) -> ParentAccount | None:
    return db.get(ParentAccount, parent_id)
