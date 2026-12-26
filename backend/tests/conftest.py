from collections.abc import Generator

import pytest
from app.database.session import engine
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy import text


@pytest.fixture(autouse=True)
def clean_database() -> Generator[None, None, None]:
    from app.modules.accounts.rate_limit import auth_limiter

    limiter_events = getattr(auth_limiter, "_events", None)
    if limiter_events is not None:
        limiter_events.clear()
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE audit_events, parent_consents, learner_profiles, parent_sessions, "
                "auth_tokens, parent_accounts CASCADE"
            )
        )
    yield


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client
