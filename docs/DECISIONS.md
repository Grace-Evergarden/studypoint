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
