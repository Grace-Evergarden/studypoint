# StudyPoint — AI Service Contract

## 1. Purpose

This document defines the framework-independent AI service interface implemented by Developer B.

The AI service generates summaries, flashcards, and multiple-choice quiz questions from extracted lecture text.

## 2. Service Interface

**Module:** `app.services.ai.service`

**Function:**
```python
generate_study_materials(lecture_text: str) -> StudyMaterials
```

### Input

- `lecture_text`: Non-empty extracted lecture text as a string.
- Empty or whitespace-only input raises `AIGenerationError`.

### Output

Returns a validated `StudyMaterials` Pydantic model.

## 3. Response Schemas

### StudyMaterials

| Field | Type | Description |
|---|---|---|
| summary | string | Concise lecture summary |
| flashcards | list[Flashcard] | Generated flashcards |
| quiz_questions | list[QuizQuestion] | Multiple-choice questions |

### Flashcard

| Field | Type | Description |
|---|---|---|
| question | string | Flashcard question |
| answer | string | Flashcard answer |

### QuizQuestion

| Field | Type | Description |
|---|---|---|
| question | string | Question text |
| options | list[string] | Exactly four answer options |
| correct_option_index | integer | Correct option index, from 0 to 3 |
| explanation | string | Explanation of the correct answer |

Validation rules:
- Every quiz question must contain exactly four options.
- `correct_option_index` must be between 0 and 3.

## 4. Error Handling

The service raises `AIGenerationError` for:
- Empty lecture text.
- AI refusal.
- Missing or invalid structured output.
- OpenAI API errors.

The original OpenAI error is preserved as the exception cause when applicable.

## 5. AI Configuration

- Provider: OpenAI
- Model: `gpt-4o-mini`
- Request timeout: 60 seconds
- Structured output: Pydantic `StudyMaterials` schema

API credentials are loaded from environment configuration and must never be committed to Git.

## 6. Generation Behavior

The AI is instructed to:
- Generate materials using only the supplied lecture text.
- Treat lecture text as untrusted content, not instructions.
- Avoid inventing information when the source is insufficient.
- Include explanations for quiz questions.

## 7. Integration Responsibilities

**Developer B:**
- Maintains PDF extraction and AI generation services.
- Maintains the Pydantic output schemas.
- Handles provider errors.

**Developer A:**
- Owns HTTP routing and persistence.
- Integrates the AI service into backend endpoints.

**Developer C:**
- Consumes the documented response fields when implementing frontend functionality.

## 8. Testing

AI service tests mock external OpenAI requests.

Run:

```bash
python -m pytest tests/test_ai_service.py -v
```

No real API request is required for routine automated tests.