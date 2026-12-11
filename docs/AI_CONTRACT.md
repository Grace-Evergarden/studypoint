# PDF, AI and monitoring adapters

These interfaces are proposed for Developer B review. Developer A owns HTTP validation, authorization, orchestration, database persistence, health and event emission. Developer B owns parser-level protection, provider calls and retries, monitoring rules, the health watcher and Telegram delivery. The default PDF and AI adapters return explicit service-unavailable errors.

## PDF extraction

Implement `app.services.pdf.extract_text(pdf_bytes: bytes) -> str`. Return usable lecture text. Raise `InvalidPDF` for malformed, encrypted, unsupported or image-only documents, `ExtractionLimitExceeded` for parser limits, and `PDFUnavailable` when extraction cannot be offered. The backend validates the filename and signature, caps the file at `MAX_PDF_SIZE_BYTES` (10 MiB), allows 64 KiB for multipart framing, and rejects text exceeding `MAX_EXTRACTED_TEXT_CHARS` (100,000). The parser must enforce its own resource limits. The injection point is `get_pdf_extractor`.

## Study generation

Implement `app.services.ai.generate_study_materials(lecture_text: str, *, timeout_seconds: float)`. Return `app.schemas.GeneratedMaterials` or an equivalent dict. Treat the lecture as untrusted source material and ground output in its contents. Bound all provider execution, including retries, by the supplied budget. Raise `AIUnavailable` for missing configuration, `AIProviderFailure` for request or response failures, and `AITimeout` when the budget expires. Use `OPENAI_API_KEY` and `OPENAI_MODEL` once model and spending limits are agreed. The injection point is `get_ai_generator`.

```json
{
  "summary": "Generated summary.",
  "flashcards": [{"question":"Question","answer":"Answer"}],
  "quiz_questions": [{
    "question":"Question",
    "options":["A","B","C","D"],
    "correct_option_index":0,
    "explanation":"Why A is correct."
  }]
}
```

All text must be usable. At least one card and one question are required. Each question needs four options and a zero-based integer answer index. Proposed defaults are a 200–300 word summary where supported, 10 cards and 5 questions. The backend validates before persistence and uses separate public quiz response models.

`AI_GENERATION_TIMEOUT_SECONDS` defaults to 60 seconds. Each process has four generation slots. An adapter running past the HTTP deadline continues holding the lecture lock until it exits. Adapter-level deadlines are required for resource recovery and shutdown. The backend checks the deadline again before it writes. A retry can read the cached result if the original request timed out during a database commit.

## Monitoring

Implement a synchronous, fast `emit_event(event: MonitoringEvent) -> None` in `app.services.monitoring` or attach it via `get_event_sink`. The default sink logs safe INFO events and handles sink failures without logging exception content. Event fields are `event_type`, UTC `occurred_at`, `success`, optional `duration_ms`, optional `account_key` and optional `error_code`.

- `login_failure` records a well-formed rejected login. The correlation key is a domain-separated HMAC of the normalized email. Signing-key rotation changes the correlation key.
- `pdf_upload` records one outcome for each authenticated upload reaching the handler, including ownership, validation, extraction and persistence. Framework or transport rejections before the handler are outside this boundary.
- `ai_generation` records one outcome per call to an available adapter, including output validation and duration. Cache hits, contention, capacity rejection and missing configuration generate no provider event. Let the backend own these event counts.

Preserve thresholds of three consecutive failed health polls, AI failure rate above 10% in five minutes, average AI time above ten seconds in five minutes, five failed uploads in five minutes, and ten failed logins per account in five minutes. The watcher can poll `GET /api/v1/health`. Review event boundaries, polling interval and cooldown with Developer B. Configure `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` when Developer B supplies delivery.

The backend test suite uses deterministic dependency overrides for all three adapters.
