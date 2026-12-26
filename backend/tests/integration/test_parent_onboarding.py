from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from app.database.session import SessionLocal
from app.modules.accounts.models import AuthToken, ParentAccount
from fastapi.testclient import TestClient
from sqlalchemy import select


class CaptureEmail:
    def __init__(self) -> None:
        self.messages: list[tuple[str, str, str]] = []

    def send_action_link(self, email: str, purpose: str, token: str) -> None:
        self.messages.append((email, purpose, token))


def register(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, email: str
) -> tuple[CaptureEmail, str]:
    import app.modules.accounts.service as service

    capture = CaptureEmail()
    monkeypatch.setattr(service, "email_sender", capture)
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "correct-horse-test-password"},
    )
    assert response.status_code == 201
    return capture, response.json()["id"]


def sign_in(client: TestClient, email: str) -> str:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "correct-horse-test-password"},
    )
    assert response.status_code == 200
    return client.cookies.get("equicate_csrf", "")


def post_as_parent(client: TestClient, csrf: str, path: str, json: dict[str, Any] | None = None):
    return client.post(path, json=json, headers={"X-CSRF-Token": csrf})


def test_register_verify_login_create_consent_and_activate(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    capture, parent_id = register(client, monkeypatch, "Parent@Example.com")
    assert capture.messages[0][1] == "verify_email"
    token = capture.messages[0][2]
    verified = client.post("/api/v1/auth/verify-email", json={"token": token})
    assert verified.status_code == 200
    assert verified.json()["email_verified_at"] is not None
    csrf = sign_in(client, "parent@example.com")
    created = post_as_parent(
        client,
        csrf,
        "/api/v1/learners",
        {"display_name": "Tomi", "class_level": "P4"},
    )
    assert created.status_code == 201
    learner = created.json()
    assert learner["status"] == "pending_consent"
    consent = post_as_parent(
        client,
        csrf,
        f"/api/v1/learners/{learner['id']}/consents",
        {"consent_scope": "learning_and_progress"},
    )
    assert consent.status_code == 201
    assert consent.json()["notice_version"] == "parent-notice-v1"
    assert client.get(f"/api/v1/learners/{learner['id']}").json()["status"] == "active"
    with SessionLocal() as db:
        parent = db.get(ParentAccount, parent_id)
        assert parent is not None


def test_duplicate_email_is_case_insensitive(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    register(client, monkeypatch, "parent@example.com")
    second = client.post(
        "/api/v1/auth/register",
        json={"email": "PARENT@example.com", "password": "correct-horse-test-password"},
    )
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "email_unavailable"


def test_wrong_password_is_rejected(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    capture, _ = register(client, monkeypatch, "wrong@example.com")
    client.post("/api/v1/auth/verify-email", json={"token": capture.messages[0][2]})
    response = client.post(
        "/api/v1/auth/login", json={"email": "wrong@example.com", "password": "incorrect-password"}
    )
    assert response.status_code == 401


def test_expired_and_reused_verification_tokens_are_rejected(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    capture, _ = register(client, monkeypatch, "token@example.com")
    token = capture.messages[0][2]
    with SessionLocal.begin() as db:
        row = db.scalar(select(AuthToken))
        assert row is not None
        row.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    expired = client.post("/api/v1/auth/verify-email", json={"token": token})
    assert expired.status_code == 400

    capture2, _ = register(client, monkeypatch, "reuse@example.com")
    token2 = capture2.messages[0][2]
    assert client.post("/api/v1/auth/verify-email", json={"token": token2}).status_code == 200
    reused = client.post("/api/v1/auth/verify-email", json={"token": token2})
    assert reused.status_code == 400


def test_password_recovery_token_is_single_use(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    capture, _ = register(client, monkeypatch, "recovery@example.com")
    client.post("/api/v1/auth/verify-email", json={"token": capture.messages[0][2]})
    response = client.post("/api/v1/auth/forgot-password", json={"email": "recovery@example.com"})
    assert response.status_code == 202
    recovery_token = capture.messages[-1][2]
    reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": recovery_token, "new_password": "updated-test-password-123"},
    )
    assert reset.status_code == 204
    reused = client.post(
        "/api/v1/auth/reset-password",
        json={"token": recovery_token, "new_password": "another-test-password-456"},
    )
    assert reused.status_code == 400
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "recovery@example.com", "password": "updated-test-password-123"},
    )
    assert login.status_code == 200


@pytest.mark.parametrize(
    ("method", "suffix", "body"),
    [
        ("GET", None, None),
        ("GET", "", None),
        ("PATCH", "", {"display_name": "Changed"}),
        ("POST", "/deactivate", None),
        ("GET", "/consents", None),
        ("POST", "/consents", {"consent_scope": "learning_and_progress"}),
        ("POST", "/consents/withdraw", None),
    ],
)
def test_parent_cannot_access_any_other_parent_learner_route(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    suffix: str | None,
    body: dict[str, Any] | None,
) -> None:
    capture_a, _ = register(client, monkeypatch, "parent-a@example.com")
    client.post("/api/v1/auth/verify-email", json={"token": capture_a.messages[0][2]})
    sign_in(client, "parent-a@example.com")
    capture_b, _ = register(client, monkeypatch, "parent-b@example.com")
    client.post("/api/v1/auth/verify-email", json={"token": capture_b.messages[0][2]})
    csrf_b = sign_in(client, "parent-b@example.com")
    created = post_as_parent(
        client,
        csrf_b,
        "/api/v1/learners",
        {"display_name": "Learner B", "class_level": "P5"},
    )
    learner_id = created.json()["id"]
    # Switch back to Parent A's session cookie captured before Parent B signed in.
    # The test client stores one cookie jar, so create an independent client with a copied session.
    assert csrf_b
    with TestClient(client.app) as parent_a:
        response = parent_a.post(
            "/api/v1/auth/login",
            json={"email": "parent-a@example.com", "password": "correct-horse-test-password"},
        )
        assert response.status_code == 200
        csrf_a = parent_a.cookies.get("equicate_csrf", "")
        path = "/api/v1/learners" if suffix is None else f"/api/v1/learners/{learner_id}{suffix}"
        response = parent_a.request(
            method,
            path,
            json=body,
            headers={"X-CSRF-Token": csrf_a} if method != "GET" else {},
        )
        if suffix is None:
            assert response.status_code == 200
            assert response.json() == []
        else:
            assert response.status_code == 404
