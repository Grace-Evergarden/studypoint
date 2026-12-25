# StudyPoint

StudyPoint is an AI-powered study assistant that turns lecture PDFs into summaries,
flashcards and practice quizzes. Students can organize lectures by course, track
flashcard learning states, and review server-scored quiz results and explanations.

Developed by **Group 9** for CSCI 3509: Introduction to Software Engineering at ADA University.

![StudyPoint quiz results](docs/screenshots/10-quiz-results.png)

## Team

| Developer | Contributions |
| --- | --- |
| Elyar Nuraliyev (A) | FastAPI backend, PostgreSQL schema and migrations, authentication, REST API, integration and release preparation |
| Kamran Gulmammedov (B) | PDF processing, OpenAI generation, monitoring rules, Telegram alerts and independent health watcher |
| Ziyaddin Musayev (C) | React/Tailwind frontend, API client, responsive study workflow, UI tests and demo documentation |

## Architecture and scope

- React + Tailwind CSS frontend communicates with a FastAPI REST API.
- PostgreSQL 17 stores users, courses, lectures, generated materials and study progress.
- The backend extracts PDF text with pypdf and calls OpenAI to generate validated study materials; credentials never belong in frontend configuration.
- Backend events are monitored for repeated login and PDF failures, AI errors and latency. A separate watcher polls backend health and sends outage alerts through the Telegram Bot API.

The MVP implements FR-01 through FR-06 and monitoring. AI chat, advanced analytics,
administration and light/dark mode are outside this release. The team demonstrated the
integrated application with real OpenAI generation. See [verification and handoffs](docs/HANDOFF.md)
for the distinction between live demonstration and automated tests.

## Quick start

Requirements: Docker with Compose v2, Node.js **24.15 or later in the 24.x line**, and npm.
Python 3.12 is needed for host-based backend development and tests. The secret-generation examples below also use Python (any modern Python 3 works).

### 1. Configure the backend

From the repository root:

```bash
cp .env.example .env
python -c 'import secrets; print(secrets.token_hex(32))'
python -c 'import secrets; print(secrets.token_hex(32))'
```

Use two different generated values for `POSTGRES_PASSWORD` and `JWT_SECRET_KEY`.
Configure the following entries in the root `.env`:

| Variable | Purpose |
| --- | --- |
| `POSTGRES_PASSWORD` | Required PostgreSQL password |
| `JWT_SECRET_KEY` | Required signing secret (at least 32 bytes) |
| `OPENAI_API_KEY` | Required for real AI generation; use your own API key and billing |
| `OPENAI_MODEL` | Optional; defaults to `gpt-4o-mini` |
| `TELEGRAM_BOT_TOKEN` | Required for live Telegram alerts |
| `TELEGRAM_CHAT_ID` | Destination chat/channel where the bot can post |
| `HEALTH_URL` | Compose watcher target; defaults to `http://backend:8000/api/v1/health` |
| `DATABASE_URL` | Only required for host-mode API and migrations; Compose constructs its own |
| `BACKEND_PORT`, `POSTGRES_PORT` | Optional host ports (8000 and 5432 by default) |

See `.env.example` for further configuration including CORS, upload and AI timeout
limits. Do not commit `.env` or share real credentials. Without an OpenAI key,
study generation returns a service-unavailable error; without Telegram credentials,
live alerts cannot be delivered.

### 2. Start the database, backend and independent watcher

```bash
docker compose up --build -d
docker compose ps
docker compose logs backend watcher
curl -fsS http://localhost:8000/api/v1/health
```

Compose waits for PostgreSQL health and applies Alembic migrations before starting
the API. The watcher is a separate container and can detect backend outages.
The API and database ports bind to loopback. Swagger UI is available at
[http://localhost:8000/docs](http://localhost:8000/docs).

### 3. Start the frontend (separate terminal)

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

Open [http://localhost:5173](http://localhost:5173), register, create a course,
upload a text-based PDF, and generate study materials. If the backend port changes,
adjust `VITE_API_BASE_URL` in `frontend/.env`. The frontend is run separately from Compose.

For a UI-only demonstration, `npm run dev:mock` uses local fixtures with
`student@example.com` / `password123`. It is not a live AI or backend test.

To stop the backend services, run `docker compose down` from the root. The named
PostgreSQL volume preserves data across restarts; `docker compose down -v` **deletes**
that volume and all stored data.

## Host-based backend development

Use the same root `.env` with `DATABASE_URL` set to
`postgresql+psycopg://studypoint:<password>@localhost:5432/studypoint`
(substitute the URL-encoded password and match any custom user, database or port).

```bash
docker compose up -d --wait db
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
cd backend
python -m alembic upgrade head
python -m uvicorn app.main:create_app --factory --reload
```

For a host-based watcher, run `HEALTH_URL=http://localhost:8000/api/v1/health python -m app.services.monitoring.watcher_runner`
from `backend/` in another terminal with the virtual environment activated and Telegram
credentials available via the root `.env` or environment. Do not run this alongside
the Compose watcher for the same backend.

## Testing

### Backend

Install development requirements as above. Use a dedicated PostgreSQL test database;
the integration suite creates and deletes a randomly named disposable database.

```bash
# From the repository root, with the virtual environment activated:
export TEST_POSTGRES_PASSWORD=$(python -c 'import secrets; print(secrets.token_hex(24))')
docker compose -f compose.test.yaml up -d --wait
export TEST_DATABASE_URL="postgresql+psycopg://studypoint_test:${TEST_POSTGRES_PASSWORD}@127.0.0.1:55432/studypoint_test"
(cd backend && python -m pytest -q)
docker compose -f compose.test.yaml down
```

Without `TEST_DATABASE_URL`, database-dependent tests are skipped. Routine tests
mock external AI and Telegram requests and do not require paid API access.

### Frontend

```bash
cd frontend
npm ci
npm run lint
npm test
npm run build
npx playwright install chromium
npm run test:e2e
```

Playwright defaults to mock mode. See [frontend testing](frontend/README.md) for the
optional real-backend suite (which may incur OpenAI charges).

### Live monitoring check

In an authorized local test deployment with Telegram configured, run
`docker compose stop backend` while leaving the watcher running. Check
`docker compose logs -f watcher` and the Telegram channel for an outage alert after
three consecutive failed checks (30-second polling). Restore the backend with
`docker compose start backend`, then check the health endpoint. Recovery resets
the watcher state; it does not send a recovery notification.

## Documentation

- [Developer Contract](DEVELOPER_CONTRACT.md)
- [REST API](docs/API.md)
- [Database design](docs/DATA_MODEL.md)
- [PDF, AI and monitoring integration](docs/AI_CONTRACT.md)
- [Technical decisions](docs/DECISIONS.md)
- [Development handoffs and release verification](docs/HANDOFF.md)
- [Demo walkthrough](docs/DEMO.md)
- [Frontend setup and testing](frontend/README.md)
