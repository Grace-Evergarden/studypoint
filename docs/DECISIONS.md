# StudyPoint — Technical Decisions

This document records architectural decisions, technical conventions, and changes agreed upon by the development team.

## Decision Statuses

- **Accepted:** Approved and applicable to development.
- **Proposed:** Awaiting team approval.
- **Superseded:** Replaced by a subsequent decision.

## 1. Accepted Decisions

### DEC-001 — Technology Stack

**Date:** 2026-12-08  
**Status:** Accepted

| Component | Technology |
|---|---|
| Frontend | React + Tailwind CSS |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| AI provider | OpenAI API |
| Monitoring | Python logging, health checks, Telegram Bot API |
| Version control | Git + GitHub |

### DEC-002 — Application Architecture

**Date:** 2026-12-08  
**Status:** Accepted

- Monorepo containing the frontend and backend.
- Modular monolith backend.
- REST API with the `/api/v1` prefix.
- Independent health watcher process.
- Version-controlled database migrations.
- AI provider access exclusively through the backend.

### DEC-003 — Repository Visibility

**Date:** 2026-12-08  
**Status:** Accepted

The GitHub repository is public. Credentials, environment files, private user data, and other sensitive information must not be committed.

### DEC-004 — Development Scope

**Date:** 2026-12-08  
**Status:** Accepted

The MVP scope and developer responsibilities are defined in `DEVELOPER_CONTRACT.md`.

Optional features must not interfere with the completion of mandatory requirements.

## 2. Proposed Decisions

### DEC-005 — Git Workflow

**Date:** 2026-12-08  
**Status:** Proposed

- Maintain a single shared `main` branch.
- Use short-lived feature branches.
- Open pull requests directly against `main`.
- Require at least one teammate review before merging.
- Merge only after relevant tests pass.
- Remove the dedicated integration branch.

**Rationale:** Reduce collaboration overhead during the short development sprint.

### DEC-006 — Backend Dependencies

**Date:** 2026-12-08  
**Status:** Proposed

| Purpose | Technology |
|---|---|
| Python version | Python 3.13 |
| Application server | Uvicorn |
| ORM | SQLAlchemy |
| PostgreSQL driver | Psycopg 3 |
| Database migrations | Alembic |
| Configuration | Pydantic Settings |
| Password hashing | Argon2 via pwdlib |
| Authentication | PyJWT |
| Testing | pytest + HTTPX |

### DEC-007 — API Conventions

**Date:** 2026-12-08  
**Status:** Proposed

- Integer resource identifiers.
- `snake_case` JSON field names.
- JSON request and response bodies, except multipart PDF uploads.
- JWT Bearer authentication.
- Consistent error response format.
- Server-side resource ownership verification.

Exact payloads, token configuration, error schemas, and status codes shall be documented in `docs/API.md`.

### DEC-008 — Database Conventions

**Date:** 2026-12-08  
**Status:** Proposed

- Synchronous SQLAlchemy sessions.
- Integer primary keys.
- `snake_case` table and column names.
- Foreign key constraints for related entities.
- Cascade deletion of dependent course and lecture data.
- Local PostgreSQL for development.
- Database credentials supplied through environment variables.

The complete database schema shall be documented in `docs/DATA_MODEL.md`.

### DEC-009 — PDF Processing

**Date:** 2026-12-08  
**Status:** Proposed

- Maximum PDF upload size: 10 MB.
- Persist extracted lecture text in PostgreSQL.
- Discard original PDF files after successful extraction.
- Reject malformed PDFs and PDFs without extractable text.

### DEC-010 — AI Generation

**Date:** 2026-12-08  
**Status:** Proposed

- Generation timeout: 60 seconds.
- Persist validated AI-generated study materials.
- Return existing study materials on repeated generation requests.
- Mock external AI requests during routine automated testing.

Detailed service interfaces and output schemas shall be documented in `docs/AI_CONTRACT.md`.

## 3. Outstanding Decisions

- Exact REST API request and response schemas.
- API error response structure.
- Database entity definitions and constraints.
- JWT expiration and configuration.
- Quiz submission payload.
- PDF extraction library.
- OpenAI model and spending limits.
- AI retry and failure handling.
- Monitoring event interfaces.
- Health watcher polling interval.
- Monitoring alert cooldown and recovery behavior.
- Frontend development configuration.
- Deployment environment.

## 4. Amendment Procedure

New decisions shall include:

- Unique decision identifier.
- Date.
- Status.
- Description and rationale.

Breaking changes require approval from affected developers. Superseded decisions shall remain documented for historical reference.

Related implementation, documentation, and tests must be updated consistently.

## Developer A implementation baseline

### DEC-011 — Runtime and deployment

**Date** December 11, 2026
**Status** Approved for Developer A implementation by the task brief. Developer B and C review pending for shared configuration.

Python 3.12 and PostgreSQL 17 are the implementation targets. The task brief takes precedence over the proposed Python 3.13 entry in DEC-006. Compose runs one API instance with startup migrations. Integration tests use a separate PostgreSQL configuration. The Cloud task uses `feature/backend-core` for commits. The README and Developer Contract differ on their proposed PR target, which remains subject to team resolution.

### DEC-012 — Backend interfaces

**Date** December 11, 2026
**Status** Proposed for Developers B and C.

The task brief defines JWT Bearer auth, lowercased email identity, resource ownership, error envelopes, CORS and synchronous adapters. The baseline is in [API.md](API.md) and [AI_CONTRACT.md](AI_CONTRACT.md). Explicit 503 responses let frontend integration proceed before provider adapters are available.

### DEC-013 — Study integrity and concurrency

**Date** December 11, 2026
**Status** Developer A implementation decision. Developer B review pending for the adapter timeout contract.

A PostgreSQL advisory lock per lecture guards provider work across processes. Each active generation occupies one dedicated connection and one bounded worker, with no open transaction during the provider call. Composite foreign keys constrain attempt answers to their quiz lecture. This adds `lecture_id` to attempt answers and preserves ownership through the parent tables.

## Developer C frontend baseline

### DEC-014 — Frontend configuration

**Date** December 14, 2026
**Status** Proposed for Developers A and B.

- React 19, Vite, Tailwind CSS 4 and React Router, written in plain JavaScript (JSX). Node.js 20 or newer.
- The development server runs on port 5173, which matches the backend's default `CORS_ALLOWED_ORIGINS`.
- `VITE_API_BASE_URL` sets the backend URL (default `http://localhost:8000/api/v1`). `VITE_USE_MOCKS=true` or `npm run dev:mock` runs the UI on in-browser fixtures.
- The JWT is kept in memory only, as proposed in `API.md`. A reload or a 401 response returns the student to the login page.
- Tests: Vitest + Testing Library for components, Playwright for end-to-end tests (mock mode by default, optional real-backend suite).

## Release implementation record — December 25, 2026

The following records the observed integrated implementation, not new team approvals.
Historical proposals above remain historical; the actual runtime target is Python
3.12, PostgreSQL 17 and Node.js 24.15+ within the 24.x line for the frontend toolchain.

- The backend, database and independent watcher run in Compose; the frontend runs
  separately and talks to the API over REST.
- PDF extraction uses pypdf; extracted text is persisted and original PDFs are not retained.
- The integrated OpenAI adapter uses `gpt-4o-mini` by default, a configurable 60-second
  overall generation budget and no automatic provider retries.
- The watcher polls every 30 seconds with three consecutive failed checks required
  for an outage alert; recovery resets its alert state. Event-based Telegram alerts
  use the proposal thresholds and a five-minute cooldown.
- The UI keeps JWTs in memory and uses server-calculated quiz scores.
- The demonstrated `fix/integration` branch is the release candidate. The final PR
  targets `main` after review. No API or schema change is introduced by release cleanup.
