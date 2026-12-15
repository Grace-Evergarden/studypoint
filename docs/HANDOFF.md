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

## Developer C — December 14, 2026

**Branch** `feature/study-ui` (based on `feature/backend-core`)
**Requirement IDs** FR-01 – FR-06 (frontend), UI quality
**Status** Ready for review.

### Completed

- React 19 + Vite + Tailwind CSS 4 app in `frontend/` with React Router. Pages: login, register, courses, course lectures and upload, lecture study page (summary, flashcards, quiz), 404.
- API client implementing every route in [API.md](API.md): Bearer token, JSON and multipart upload, error envelope parsing, friendly messages for all documented error codes, automatic sign-out on 401.
- Flashcard flip, known/learning persistence with rollback on failure, "still learning" filter, keyboard shortcuts. Quiz with all-answers-required submission, server-scored results, correct answers, explanations and retake.
- Mock API with fixtures (`npm run dev:mock`) so the UI can be developed and demonstrated without a backend. It is clearly labelled in the UI and is not an AI integration test.
- Documentation: [frontend/README.md](../frontend/README.md), [DEMO.md](DEMO.md), screenshots in `docs/screenshots/`. Root README has a frontend setup section.

### Public interfaces or schema changes

None. The frontend uses `docs/API.md` exactly as written. No backend files were changed.

### Tests run and observed results

- `npm run lint`: no errors. `npm run build`: succeeded.
- `npm test`: 28 Vitest tests passed (HTTP client, validation, flashcards, quiz, lecture page states).
- `npm run test:e2e`: 19 Playwright tests passed in mock mode (9 desktop, 9 mobile viewport, 1 screenshot run). Run with the system Chrome via `PW_CHROMIUM_PATH` because the Playwright browser download was blocked in the work environment.
- `real-backend.spec.js`: 6 tests passed against the real FastAPI app from `feature/backend-core` with PostgreSQL 16, Alembic `0001` applied, and Developer B's pypdf extractor from `feature/pdf-processing` wired in through `get_pdf_extractor`. Covered registration, course CRUD across sessions, server rejection of a fake PDF, real PDF upload, generation, flashcard state persistence, server-scored quiz and cross-student 404. CORS worked with the default origins.

### Tests not run / limitations

- The AI adapter used in the real-backend run was a **local deterministic stub** (B's OpenAI adapter is not merged yet). The frontend has **not** been verified with a real OpenAI response; this remains a Definition of Done item.
- Tested in Chrome only (desktop and mobile emulation). Firefox/Safari not tested.
- Telegram monitoring is Developer B's deliverable and was not exercised.

### Review notes on the API contract

- No `GET /courses/{id}` or `GET /lectures/{id}`; the UI reads names from the list endpoints. Works fine; a single-resource endpoint would be a nice-to-have, not a blocker.
- Token kept in memory as proposed, so a page reload requires signing in again. Acceptable for the MVP; recorded as DEC-014 (proposed).

### Actions required from other developers

- **Developer A:** review the frontend PR; confirm DEC-014; optionally add a `frontend` Compose service (not added to avoid changing A-owned files).
- **Developer B:** after merging the AI adapter, run `real-backend.spec.js` (see frontend README) to verify generation with the real provider. The UI already handles `AI_TIMEOUT`, `AI_PROVIDER_FAILURE`, `AI_SERVICE_UNAVAILABLE`, `GENERATION_BUSY` and `GENERATION_IN_PROGRESS`.

### Next step

Merge after review, then run the full demo in [DEMO.md](DEMO.md) with the real AI adapter and Telegram watcher.
