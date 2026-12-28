# Equicate platform

Phase 1 foundation for a parent-managed maths learning platform for Nigerian Primary 4–6 pupils. This repository contains the API, PostgreSQL schema, parent authentication, learner profiles, consent, authorization, audit events, and the responsive React shell. Learning content, assessments, AI, payments, admin workflows, workers, Redis, and analytics are deferred.

## Requirements

- Docker Compose
- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Node.js 22 and npm

## Run locally

1. Copy `.env.example` to `.env` and adjust values if needed.
2. Start PostgreSQL and the API:

   ```sh
   docker compose up --build
   ```

3. In another terminal, apply the database migration:

   ```sh
   uv sync --group dev
   uv run alembic upgrade head
   ```

4. Start the React app:

   ```sh
   cd frontend
   npm ci
   npm run dev
   ```

Open the frontend at <http://localhost:5173> and the API documentation at <http://localhost:8000/docs>. The API readiness endpoint is `/readyz`; migration must complete before database-backed routes are used. In development, verification and password recovery messages with their single-use links are written to the API console. Production uses SMTP settings and never logs those links.

## Checks

```sh
uv run ruff check backend
uv run mypy backend/app
uv run pytest
uv run alembic downgrade base
uv run alembic upgrade head
cd frontend
npm ci
npm run typecheck
npm run lint
npm test -- --run
npx playwright install chromium
npm run test:e2e
npm run build
```

Backend integration tests use the PostgreSQL database configured by `DATABASE_URL`. Run them after migrations. The CI workflow starts PostgreSQL 16, applies the migration, runs all backend checks, then runs frontend type checks, lint, unit tests, the production build, and the Playwright onboarding test. Local browser installation requires an operating system supported by the installed Playwright release.

## Architecture

The API is a modular monolith. FastAPI routes use Pydantic request/response models, services own domain rules, and SQLAlchemy 2 models persist to PostgreSQL. Schema changes are made only through Alembic migrations. Parent sessions use opaque server-side session records and secure HTTP-only cookies; state-changing signed-in requests use a CSRF token. Learner ownership is checked by a shared service dependency and returns the same 404 for missing and non-owned learner IDs.

## Current scope decisions

See [docs/DECISIONS.md](docs/DECISIONS.md). Curriculum metadata is intentionally marked as a draft and unreviewed. No learning-intelligence or AI modules are present in this phase.
