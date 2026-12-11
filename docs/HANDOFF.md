# StudyPoint handoff

## Developer A — December 11, 2026

**Branch** `feature/backend-core`
**Status** Ready for review. Shared API and adapter decisions await Developer B and C review.

FR-01 through FR-06 have backend routes, request and response schemas, authorization, persistence and automated coverage. The backend also provides PostgreSQL health checks and safe monitoring hooks. Alembic revision `0001` creates the nine application tables. Compose defines the backend and database with loopback ports, a named database volume and startup migrations. The dedicated test configuration uses ephemeral PostgreSQL storage.

### Verification

- Python 3.12, PostgreSQL 17 and Docker Compose v2 were available in Cloud. Podman was unavailable.
- From `backend/`, `TEST_DATABASE_URL=postgresql+psycopg://postgres@127.0.0.1:32768/studypoint_test ../work/backend-venv/bin/python -m pytest -q` passed 22 tests. The suite created a separate random database, applied the initial migration twice and verified migration metadata. It exercised the backend workflow with PDF, AI and monitoring overrides.
- `../work/backend-venv/bin/pip check` found no broken requirements. The suite emitted one Starlette test-client deprecation warning from AnyIO.
- The Compose configuration validated. The Cloud Docker build required the session CA as a temporary BuildKit secret. It exposed a permissions issue in the non-root runtime, which the Dockerfile now addresses. A clean rebuild then hit Cloud disk exhaustion. Copying the corrected application files into the task container let the non-root process start. HTTP health, registration, login, course creation and persistence across a container restart passed there.
- A clean build of the final Dockerfile and the deployment at the target site still require local verification. No live provider, Telegram or frontend verification was performed.

### Integration and review

- Developer B should review [the adapter and event contracts](AI_CONTRACT.md), supply PDF and AI adapters, wire the event sink and health watcher, and verify Telegram in an authorized environment. Review the upload-event boundary and confirm provider deadlines, model and budget.
- Developer C should review [the API contract](API.md) and wire the frontend to Bearer auth, multipart uploads, study and attempt payloads. Add the browser origin and handle the adapter-unavailable responses during integration.
- The reviewing developer can repeat the PostgreSQL suite with the [README steps](../README.md), run a fresh Compose build, confirm startup migrations and check persistence after restarting. The existing tracked `.DEVELOPER_CONTRACT.md.kate-swp` is a candidate for removal in a separate approved change. The ignore rule covers future Kate swap files.
