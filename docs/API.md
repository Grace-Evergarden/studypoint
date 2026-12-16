# StudyPoint API

This implementation baseline awaits review by Developers B and C. Swagger UI is at `/docs` and the OpenAPI document is at `/openapi.json`. Prefix the routes below with `/api/v1`. Request and response fields use snake_case. IDs are positive integers. Send `Authorization: Bearer <access_token>` on student routes. The proposed frontend policy stores the token in memory and prompts for sign-in after a reload or 401.

| Method and path | Access | Request | Success |
| --- | --- | --- | --- |
| POST `/auth/register` | Public | `email`, `password` (8–128 characters) | 201 account |
| POST `/auth/login` | Public | `email`, `password` | 200 token |
| GET `/courses` | Student | | 200 array of courses |
| POST `/courses` | Student | `name` (1–120 trimmed characters) | 201 course |
| PATCH `/courses/{id}` | Student | `name` (1–120 trimmed characters) | 200 course |
| DELETE `/courses/{id}` | Student | | 204, empty body |
| GET `/courses/{id}/lectures` | Student | | 200 array of lecture metadata |
| POST `/courses/{id}/lectures` | Student | Multipart `file` | 201 lecture metadata |
| POST `/lectures/{id}/generate` | Student | | 200 study materials |
| GET `/lectures/{id}/study` | Student | | 200 study materials |
| PATCH `/flashcards/{id}/state` | Student | `state` (`known` or `learning`) | 200 saved state |
| POST `/lectures/{id}/attempts` | Student | `answers` array | 201 scored attempt |
| GET `/health` | Public | | 200 database healthy |

## Account, course and lecture

Register or log in with `{"email":"student@example.com","password":"example-password"}`. The backend trims and lowercases email addresses. Timestamps are ISO 8601 with a UTC offset. Login uses HS256 with a default lifetime of 3600 seconds. Authentication failures include `WWW-Authenticate: Bearer`.

- Account example `{"id":1,"email":"student@example.com","created_at":"2026-12-11T12:00:00Z"}`
- Token example `{"access_token":"<signed-jwt>","token_type":"bearer","expires_in":3600}`
- Course request example `{"name":"Database Systems"}`
- Course response example `{"id":1,"name":"Database Systems","created_at":"2026-12-11T12:00:00Z"}`

Upload through `FormData` with one `file` field. Let the browser supply the multipart boundary. The backend checks ownership, filename, file signature and size before calling the PDF adapter for parser-level validation. The title comes from the sanitized filename. Lists return metadata and a material availability flag.

```json
{"id":1,"course_id":1,"title":"Introduction to Databases","original_filename":"Introduction to Databases.pdf","has_study_materials":false,"created_at":"2026-12-11T12:00:00Z"}
```

## Study and quiz

Generation reuses the first successful result. Concurrent requests may return 409. Failures can be retried. Study and generation responses expose question text and choices. Quiz keys and explanations are returned upon submission.

```json
{
  "lecture_id": 1,
  "summary": "A primary key uniquely identifies a row.",
  "flashcards": [{"id":1,"question":"What identifies a row?","answer":"A primary key.","state":"learning"}],
  "quiz_questions": [{"id":1,"question":"Which key is unique?","options":["Foreign","Primary","None","All"]}]
}
```

Send `{"state":"known"}` to update a flashcard. The response has `flashcard_id`, `state` and `updated_at`.

Send exactly one answer per question. Option indexes are zero-based integers. The server calculates the score and percentage. Retakes produce independent attempt IDs.

```json
{"answers":[{"question_id":1,"selected_option_index":1}]}
```

```json
{
  "attempt_id": 1,
  "score": 1,
  "total_questions": 1,
  "percentage": 100.0,
  "results": [{"question_id":1,"selected_option_index":1,"correct_option_index":1,"is_correct":true,"explanation":"A primary key is unique."}]
}
```

## Errors and health

```json
{"error":{"code":"COURSE_NOT_FOUND","message":"Course not found."}}
```

| Status | Codes and conditions |
| --- | --- |
| 400 | `HTTP_400` malformed request body |
| 401 | `INVALID_CREDENTIALS` missing, expired or invalid credentials, or failed login |
| 404 | `COURSE_NOT_FOUND`, `LECTURE_NOT_FOUND`, `FLASHCARD_NOT_FOUND` for missing or inaccessible resources, `STUDY_MATERIALS_NOT_FOUND` before generation |
| 409 | `EMAIL_ALREADY_REGISTERED`, `GENERATION_IN_PROGRESS` |
| 413 | `PDF_TOO_LARGE` PDF or multipart transport limit |
| 415 | `UNSUPPORTED_FILE_TYPE` PDF filename or signature missing |
| 422 | `INVALID_REQUEST`, `INVALID_PDF`, `EXTRACTION_LIMIT_EXCEEDED`, `INVALID_QUIZ_ANSWERS` |
| 500 | `INTERNAL_ERROR` unexpected server error |
| 502 | `AI_PROVIDER_FAILURE` provider or output validation failure |
| 503 | `PDF_SERVICE_UNAVAILABLE`, `PDF_SERVICE_FAILURE`, `AI_SERVICE_UNAVAILABLE`, `GENERATION_BUSY` |
| 504 | `AI_TIMEOUT` |

Health is a deliberate exception to the error envelope. Its bounded PostgreSQL check returns `{"status":"healthy","database":"healthy"}` with 200 or `{"status":"unhealthy","database":"unavailable"}` with 503.

Set `CORS_ALLOWED_ORIGINS` to a JSON list of exact frontend origins. The default includes localhost and 127.0.0.1 on port 5173.
