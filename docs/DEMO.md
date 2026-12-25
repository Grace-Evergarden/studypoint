# StudyPoint demo script

Approximate length: 6–8 minutes. Screenshots of every step are in [`screenshots/`](screenshots/).

## Before the demo

1. Start PostgreSQL and the backend (root [README](../README.md)) and check `GET /api/v1/health` returns `healthy`.
2. Set the root `.env` OpenAI and Telegram credentials (see the README). Confirm the independent watcher is running with `docker compose ps`.
3. Start the frontend: `cd frontend && npm run dev`, open <http://localhost:5173>.
4. Have a short lecture PDF with selectable text ready (`frontend/tests/e2e/fixtures/sample-lecture.pdf` works).
5. Backup plan if the backend or AI is unavailable: `npm run dev:mock` (say clearly that it uses mock data).

## Walkthrough

| # | Step | What to point out | Requirement |
| --- | --- | --- | --- |
| 1 | Open `/courses` while signed out | Redirected to login | FR-01 |
| 2 | Register with a too-short password, then a valid one | Inline validation, automatic sign-in | FR-01 |
| 3 | Create "Database Systems", rename it, create and delete a second course | Confirmation dialog before delete | FR-02 |
| 4 | Open the course and try uploading a `.txt` file | Rejected before upload | FR-03 |
| 5 | Upload the lecture PDF | "Not generated" badge on the new lecture | FR-03 |
| 6 | Open the lecture and click **Generate with AI** | Loading state, then the real AI summary | FR-04 |
| 7 | Flashcards tab: flip a card (click or Space), mark one known | Progress bar, "Still learning" filter | FR-05, FR-06 |
| 8 | Sign out and back in, reopen the lecture | Learning state was saved by the backend | FR-06 |
| 9 | Quiz tab: answer all questions, submit | Server-calculated score, correct answers and explanations, retake | FR-05, FR-06 |
| 10 | Resize the browser to phone width | Responsive layout | UI quality |
| 11 | (Developer B) Run `docker compose stop backend`, then restore it with `docker compose start backend` after the alert | Telegram "backend unavailable" alert from the watcher | Monitoring |

## Talking points for the frontend

- The UI only uses the documented REST API; the quiz answer key is never sent to the browser before submission.
- Each backend error code has a friendly message; network failures say the server cannot be reached.
- Tests: 28 Vitest unit/component tests, Playwright e2e on desktop and mobile, plus a real-backend e2e suite.
