from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.modules.accounts.dependencies import AuthContext, get_auth_context
from app.modules.accounts.rate_limit import auth_limiter
from app.modules.accounts.schemas import (
    EmailRequest,
    LoginRequest,
    ParentView,
    RegisterRequest,
    ResetPasswordRequest,
    TokenRequest,
)
from app.modules.accounts.service import (
    login,
    logout,
    register,
    request_password_reset,
    reset_password,
    verify_email,
)

router = APIRouter()


def _limit(request: Request, action: str) -> None:
    auth_limiter.check(f"{action}:{request.client.host if request.client else 'unknown'}", 8, 60)


def _set_session(response: Response, secret: str, csrf: str, expires_at: datetime) -> None:
    max_age = max(0, int((expires_at - datetime.now(UTC)).total_seconds()))
    response.set_cookie(
        settings.session_cookie_name,
        secret,
        max_age=max_age,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )
    response.set_cookie(
        settings.csrf_cookie_name,
        csrf,
        max_age=max_age,
        httponly=False,
        secure=settings.session_cookie_secure,
        samesite="strict",
        path="/",
    )


@router.post("/register", response_model=ParentView, status_code=201)
def create_account(
    payload: RegisterRequest, request: Request, db: Session = Depends(get_db)
) -> ParentView:
    _limit(request, "register")
    return ParentView.model_validate(register(db, payload))


@router.post("/login", response_model=ParentView)
def sign_in(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> ParentView:
    _limit(request, "login")
    parent, secret, csrf, expires_at = login(db, str(payload.email), payload.password)
    _set_session(response, secret, csrf, expires_at)
    return ParentView.model_validate(parent)


@router.post("/logout", status_code=204)
def sign_out(
    auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)
) -> Response:
    logout(db, auth.parent, auth.session)
    response = Response(status_code=204)
    response.delete_cookie(settings.session_cookie_name, path="/")
    response.delete_cookie(settings.csrf_cookie_name, path="/")
    return response


@router.post("/verify-email", response_model=ParentView)
def verify(payload: TokenRequest, request: Request, db: Session = Depends(get_db)) -> ParentView:
    _limit(request, "verify")
    return ParentView.model_validate(verify_email(db, payload.token))


@router.post("/forgot-password", status_code=202)
def forgot(
    payload: EmailRequest, request: Request, db: Session = Depends(get_db)
) -> dict[str, str]:
    _limit(request, "forgot")
    request_password_reset(db, str(payload.email))
    return {"message": "If an account matches, a recovery link has been sent."}


@router.post("/reset-password", status_code=204)
def reset(
    payload: ResetPasswordRequest, request: Request, db: Session = Depends(get_db)
) -> Response:
    _limit(request, "reset")
    reset_password(db, payload.token, payload.new_password)
    return Response(status_code=204)


@router.get("/me", response_model=ParentView)
def me(auth: AuthContext = Depends(get_auth_context)) -> ParentView:
    return ParentView.model_validate(auth.parent)
