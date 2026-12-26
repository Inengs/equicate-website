# Phase 1 implementation decisions

- Keep the deployable as one FastAPI modular monolith. Phase 1 modules are accounts, learners, curriculum metadata, and audit; no Learning Intelligence Engine, AI, worker, or analytics modules are added.
- Use synchronous SQLAlchemy sessions for this initial API. The database remains PostgreSQL 16 and request/service boundaries are kept explicit.
- Store email in normalized case-folded form and enforce a unique PostgreSQL index on `lower(email)` so mixed-case duplicates cannot register.
- Use opaque random session cookies backed by revocable database rows. Store only SHA-256 digests for session and one-time token values. Use a readable CSRF cookie paired with an `X-CSRF-Token` request header for signed-in state changes.
- Email verification and password recovery tokens expire and can be used once. Development prints the action link to the API console. Outside development, SMTP must be configured; SMTP links are never logged.
- Keep the authentication rate limiter in process behind the `RateLimiter` protocol. It is suitable for one local API process; a shared backend is deferred until multi-process deployment.
- Parent consent is versioned by `CONSENT_NOTICE_VERSION` and applies to `learning_and_progress`. A new learner starts as `pending_consent`; granting the current version activates the learner, and withdrawal returns the learner to `pending_consent`.
- Seed one curriculum row, “Nigeria Primary Mathematics (draft, unreviewed)”, only to support class selection and learner setup. It is not represented as approved curriculum content.
- Collect only a learner nickname and class level. Parent identity is email-based; child email, phone, surname, and location fields do not exist.
- Keep email delivery behind an interface. Local development uses console delivery. Production SMTP is an initial integration point; provider selection and operational credentials remain deployment configuration.
- The initial shell provides routes for landing, sign up, sign in, verification, recovery, learner setup, parent dashboard, and settings. Progress cards say “Progress coming soon” because learning features are outside this phase.

## Deferred

- Learning Intelligence Engine, curriculum content review, lessons, tutoring, assessments, progress calculations, recommendations, student access, subscriptions/payments, admin content workflow, Redis, background workers, and analytics.
- Production email provider credentials, deployment hosting, privacy/legal review, retention/deletion request operations, and operational monitoring beyond health/readiness endpoints.
- Multi-process/distributed rate limiting and session retention cleanup.
