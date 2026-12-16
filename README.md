# StudyPoint

StudyPoint is an AI-powered study assistant that transforms lecture PDFs into summaries, flashcards and practice quizzes.

Developed by Group 9 for CSCI 3509: Introduction to Software Engineering at ADA University.

## Technology Stack

- Frontend: React + Tailwind CSS
- Backend: Python + FastAPI
- Database: PostgreSQL
- AI: OpenAI API
- Monitoring: Python logging, health checks and Telegram Bot API

## Repository Structure

- `backend/` — REST API, database, AI services and monitoring.
- `frontend/` — Web application and user interface.
- `docs/` — Technical documentation and development handoffs.

## Development

All contributors must follow the [Developer Contract](DEVELOPER_CONTRACT.md).

Development takes place on feature branches, with reviewed pull requests targeting the `main` branch.

## Project Status

Under active development.

## Backend setup

Use Python 3.12 and Docker with Compose v2. The database image is PostgreSQL 17. A compatible Podman Compose provider can use the same files where it supports the Compose health dependencies.

Copy `.env.example` to `.env`. Generate two independent values with `python -c 'import secrets; print(secrets.token_hex(32))'` and use them for `POSTGRES_PASSWORD` and `JWT_SECRET_KEY`. For the host-based API, set `DATABASE_URL` to `postgresql+psycopg://studypoint:<password>@localhost:5432/studypoint`, replacing the placeholder with the URL-encoded password and matching any custom database name, user or port. Keep `.env` private.

### Host-based development

Start the database from the repository root, then install dependencies, migrate and start the API.

```bash
docker compose up -d --wait db
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
cd backend
python -m alembic upgrade head
python -m uvicorn app.main:create_app --factory --reload
```

Swagger UI is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) and the database health route is `/api/v1/health`. On Cloud hosts with port 8000 reserved, pass an available port with `--port`.

### Backend and database in Compose

From the repository root, start the API and database.

```bash
docker compose up --build -d
docker compose ps
docker compose logs backend
```

Compose connects to PostgreSQL through `db`, waits for its health check and applies Alembic migrations before starting the single API instance. Migration failure exits the container with an error. Ports bind to loopback. Set `BACKEND_PORT` or `POSTGRES_PORT` in `.env` to change the host ports. `docker compose down` stops and removes the containers while preserving the named database volume. `docker compose down -v` also deletes the named volume and its stored data.

For the full application, Developer C can add a frontend service and configure its API base URL and allowed browser origin. Developer B can add an independent watcher service that polls `http://backend:8000/api/v1/health` within the Compose network. The PDF and AI adapters currently return 503 until Developer B supplies implementations. OpenAI and Telegram variables in `.env.example` are integration placeholders. See the [adapter contract](docs/AI_CONTRACT.md).

### Frontend

Requires Node.js 20 or newer. With the backend running on port 8000:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). To try the UI without a backend, run `npm run dev:mock` and sign in with `student@example.com` / `password123`. Frontend tests run with `npm test` and `npm run test:e2e`. See the [frontend README](frontend/README.md) and the [demo script](docs/DEMO.md).

### Automated tests

Run the dedicated PostgreSQL service from the repository root. Use a test-only password, preferably generated as hex so it can be used directly in a URL.

```bash
export TEST_POSTGRES_PASSWORD=$(python -c 'import secrets; print(secrets.token_hex(24))')
docker compose -f compose.test.yaml up -d --wait
export TEST_DATABASE_URL="postgresql+psycopg://studypoint_test:${TEST_POSTGRES_PASSWORD}@127.0.0.1:55432/studypoint_test"
cd backend
python -m pytest -q
```

The suite requires a dedicated PostgreSQL URL with a database name ending in `_test` and a role permitted to create disposable databases. It creates a randomly named database and removes that database when finished. Without `TEST_DATABASE_URL`, only infrastructure unit checks run. With it, the suite applies and rechecks migrations and verifies the backend workflow using mocked PDF, AI and monitoring dependencies. It incurs no external provider usage. Stop the test service from the repository root with `docker compose -f compose.test.yaml down`. Its storage is ephemeral.

More details are available in the [API](docs/API.md), [data model](docs/DATA_MODEL.md) and [handoff](docs/HANDOFF.md).
