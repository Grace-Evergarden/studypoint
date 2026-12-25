# StudyPoint Frontend

React + Tailwind CSS web app for StudyPoint (Developer C). It talks to the FastAPI backend over the REST API documented in [`docs/API.md`](../docs/API.md).

![Quiz results](../docs/screenshots/10-quiz-results.png)

## Features

| Requirement | What the student can do |
| --- | --- |
| FR-01 | Register (with form validation) and sign in. Logged-out users are redirected to the login page. |
| FR-02 | List, create, rename and delete courses. Open a course to see its lectures. |
| FR-03 | Upload a lecture PDF (drag and drop or browse). Non-PDF, empty and >10 MB files are rejected before upload; the server's validation errors are shown in plain language. |
| FR-04 | Generate study materials with one click and read the AI summary. |
| FR-05 | See the generated flashcards and multiple-choice quiz. |
| FR-06 | Flip flashcards, mark them *known* / *still learning* (saved to the server), filter to cards still being learned, take the quiz and see the server-calculated score, correct answers and explanations. Retake at any time. |

Other details:

- Responsive layout (tested on desktop and a Pixel 7 sized screen).
- Loading, empty and error states on every page. Every backend error code in `docs/API.md` has a friendly message (`src/api/errors.js`).
- Quiz answer keys are never requested before submission; the score always comes from the server.
- Keyboard support: Space flips a flashcard, ← / → move between cards. Form fields have labels and the quiz uses real radio inputs.

## Getting started

Requirements: Node.js 24.15 or later in the 24.x line.

```bash
cd frontend
npm ci
cp .env.example .env    # then edit if your backend is not on localhost:8000
```

### Run against the real backend

Start the backend first (see the root [README](../README.md)), then:

```bash
npm run dev
```

Open <http://localhost:5173>. The backend's default `CORS_ALLOWED_ORIGINS` already allows this origin.

### Run without a backend (demo / mock mode)

```bash
npm run dev:mock
```

This uses an in-browser mock API (`src/api/mock.js`) that follows the same contract. Sign in with **student@example.com / password123**. A yellow banner shows that mock data is in use. Mock mode is for UI development and demos only; it is **not** an AI or backend integration test.

### Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Backend URL including the `/api/v1` prefix |
| `VITE_USE_MOCKS` | `false` | `true` runs the UI on mock data (same as `npm run dev:mock`) |

No secrets are used by the frontend. The OpenAI key stays on the backend.

## Scripts

| Command | What it does |
| --- | --- |
| `npm run dev` | Development server on port 5173 |
| `npm run dev:mock` | Development server with mock data |
| `npm run build` | Production build into `dist/` |
| `npm run preview` | Serve the production build |
| `npm run lint` | ESLint |
| `npm test` | Unit and component tests (Vitest + Testing Library) |
| `npm run test:e2e` | Browser end-to-end tests (Playwright, mock mode, desktop + mobile) |
| `npm run screenshots` | Re-create the images in `docs/screenshots/` |

## Testing

```bash
npm test                         # 28 unit/component tests
npx playwright install chromium  # first time only
npm run test:e2e                 # 18 end-to-end tests (9 desktop + 9 mobile) + screenshot run
```

If Playwright cannot download its browser, point it at an installed Chrome:
`PW_CHROMIUM_PATH=/usr/bin/google-chrome npm run test:e2e` (on Windows use the path to `chrome.exe`).

### End-to-end test against the real backend

`tests/e2e/real-backend.spec.js` drives the real FastAPI API and PostgreSQL: registration, course CRUD persisted across sessions, server-side PDF rejection, upload, generation, flashcard state persistence, a server-scored quiz and a cross-student access check. It is skipped by default.

```bash
# terminal 1: backend running on :8000 (root README)
# terminal 2:
npm run dev
# terminal 3:
E2E_REAL_BACKEND=true E2E_BASE_URL=http://localhost:5173 npx playwright test real-backend --project=chromium
```

Generation uses the integrated OpenAI adapter and requires a valid backend `OPENAI_API_KEY`. Without it the backend answers `503 AI_SERVICE_UNAVAILABLE`; real-backend tests that generate study materials may incur API charges.

## Project structure

```text
frontend/
├── index.html
├── vite.config.js            # Vite, Tailwind plugin and Vitest settings
├── playwright.config.js      # e2e settings (desktop + mobile)
├── src/
│   ├── main.jsx              # entry point
│   ├── App.jsx               # routes
│   ├── index.css             # Tailwind import + flashcard flip styles
│   ├── api/
│   │   ├── config.js         # env variables and limits
│   │   ├── http.js           # fetch wrapper: token, JSON, error envelope
│   │   ├── client.js         # one function per endpoint in docs/API.md
│   │   ├── errors.js         # ApiError + friendly messages per error code
│   │   ├── mock.js           # in-memory mock backend for dev:mock
│   │   └── fixtures.js       # sample data shaped like real responses
│   ├── auth/
│   │   ├── AuthContext.jsx   # login/logout, token kept in memory
│   │   └── RequireAuth.jsx   # protects private routes
│   ├── components/           # Layout, UploadPanel, FlashcardDeck, QuizView, ...
│   ├── pages/                # Login, Register, Courses, Course, Lecture, 404
│   └── utils/                # formatting and validation helpers
└── tests/
    ├── unit/                 # Vitest component and client tests
    └── e2e/                  # Playwright tests, sample PDF fixture
```

## Pages and routes

| Route | Page |
| --- | --- |
| `/login`, `/register` | Authentication |
| `/courses` | Course list with create / rename / delete |
| `/courses/:courseId` | Lectures of a course and PDF upload |
| `/courses/:courseId/lectures/:lectureId?tab=summary\|flashcards\|quiz` | Study page |

## Design decisions

- **Token in memory.** As proposed in `docs/API.md`, the JWT is not stored in `localStorage`. Reloading the page or a `401` response returns the student to the login page with a message. The app also signs out shortly before the token's `expires_in`.
- **No extra endpoints.** The backend has no `GET /courses/{id}` or `GET /lectures/{id}`, so names are taken from the list endpoints. This keeps the frontend within the approved contract.
- **Optimistic flashcard updates.** A card's state changes immediately and is rolled back with an error message if saving fails.
- **Generation in progress.** If the backend replies `409 GENERATION_IN_PROGRESS`, the page polls the study endpoint every 5 seconds for about a minute (the backend generation timeout).
- **Plain JavaScript.** JSX without TypeScript, and no state library, to keep the code easy for the whole team to read.
