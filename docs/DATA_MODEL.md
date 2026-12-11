# StudyPoint PostgreSQL data model

All listed columns are required. Primary and foreign keys are integers. Timestamps use PostgreSQL `timestamptz` with a default of `now()`. The application writes learning-state updates in UTC.

| Table | Attributes and constraints |
| --- | --- |
| `users` | `id` PK, normalized unique `email` varchar(320), Argon2id `password_hash` text, `created_at` |
| `courses` | `id` PK, indexed `user_id` FK, nonempty `name` varchar(120), `created_at` |
| `lectures` | `id` PK, indexed `course_id` FK, nonempty `title` and sanitized `original_filename` varchar(255), nonempty `extracted_text` text, `created_at` |
| `summaries` | `id` PK, unique `lecture_id` FK, nonempty `content` text |
| `flashcards` | `id` PK, indexed `lecture_id` FK, nonempty `question` and `answer` text |
| `flashcard_states` | `flashcard_id` PK/FK, `state` varchar(8) restricted to `learning` or `known`, `updated_at` |
| `quiz_questions` | `id` PK, `lecture_id` FK, nonempty `question` and `explanation` text, `options` JSONB with four nonempty strings, `correct_option_index` in 0–3, unique `(lecture_id, id)` |
| `quiz_attempts` | `id` PK, `lecture_id` FK, integer `score` and `total_questions` checked for positive total and `0 <= score <= total_questions`, `submitted_at`, unique `(lecture_id, id)` |
| `attempt_answers` | `id` PK, `lecture_id`, `attempt_id`, `question_id`, `selected_option_index` in 0–3, boolean `is_correct`, unique `(attempt_id, question_id)`, index on `(lecture_id, question_id)` |

```mermaid
erDiagram
    USERS ||--o{ COURSES : owns
    COURSES ||--o{ LECTURES : contains
    LECTURES ||--o| SUMMARIES : has
    LECTURES ||--o{ FLASHCARDS : has
    FLASHCARDS ||--|| FLASHCARD_STATES : tracks
    LECTURES ||--o{ QUIZ_QUESTIONS : has
    LECTURES ||--o{ QUIZ_ATTEMPTS : receives
    QUIZ_ATTEMPTS ||--|{ ATTEMPT_ANSWERS : includes
    QUIZ_QUESTIONS ||--o{ ATTEMPT_ANSWERS : references
```

The course's user owns the whole subtree. Foreign keys cascade on deletion. Composite foreign keys combine each answer's `lecture_id` with its attempt ID and question ID to enforce same-lecture integrity. The corresponding unique parent indexes also support lookup by lecture.

A PostgreSQL advisory lock per lecture serializes generation across processes. A dedicated non-pooled connection holds the lock during the provider call with no open database transaction. A second ownership check locks the lecture for persistence. The summary, cards, initial learning states and questions commit together. A unique summary per lecture adds a database guard. Quiz submissions validate the full answer set and commit the attempt and its answers together.

From `backend/`, run `python -m alembic upgrade head` to apply revision `0001`, `python -m alembic current` to inspect it and `python -m alembic check` to compare the migrated schema with model metadata. Use new revisions for subsequent changes. Downgrading revision `0001` drops the StudyPoint tables and their data.
