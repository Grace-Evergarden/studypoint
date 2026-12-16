from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from threading import Event

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.main import create_app
from app.models import AttemptAnswer, Flashcard, FlashcardState, Lecture, QuizAttempt, QuizQuestion, Summary
from app.services.ai import AIProviderFailure, AITimeout, get_ai_generator
from app.services.monitoring import get_event_sink
from app.services.pdf import InvalidPDF, get_pdf_extractor
from app.services import study as study_service
from conftest import MATERIALS, PDF, course, student, upload


def test_mocked_backend_workflow_and_restart(api, lecture):
    client, engine, events = api
    headers, course_id, lecture_id = lecture
    path = f"/api/v1/lectures/{lecture_id}"
    listing = f"/api/v1/courses/{course_id}/lectures"
    response = client.get(listing, headers=headers)
    assert response.json()[0]["original_filename"] == "Intro.pdf"
    assert response.json()[0]["title"] == "Intro"
    assert "extracted_text" not in response.json()[0]
    assert response.json()[0]["has_study_materials"] is False
    assert client.get(f"{path}/study", headers=headers).json()["error"]["code"] == "STUDY_MATERIALS_NOT_FOUND"
    response = client.post(f"{path}/generate", headers=headers)
    assert response.status_code == 200, response.text
    study = response.json()
    assert client.post(f"{path}/generate", headers=headers).json() == study
    assert client.get(f"{path}/study", headers=headers).json() == study
    assert all(set(question) == {"id", "question", "options"} for question in study["quiz_questions"])
    assert client.get(listing, headers=headers).json()[0]["has_study_materials"] is True
    assert study["flashcards"][0]["state"] == "learning"
    card_path = f"/api/v1/flashcards/{study['flashcards'][0]['id']}/state"
    assert client.patch(card_path, headers=headers, json={"state": "bad"}).status_code == 422
    assert client.patch(card_path, headers=headers, json={"state": "known"}).json()["state"] == "known"
    answers = [
        {"question_id": question["id"], "selected_option_index": 1}
        for question in study["quiz_questions"]
    ]
    attempt_path = f"{path}/attempts"
    for _ in range(2):
        attempt = client.post(attempt_path, headers=headers, json={"answers": answers})
        assert attempt.status_code == 201, attempt.text
        result = attempt.json()
        assert (result["score"], result["total_questions"], result["percentage"]) == (1, 2, 50.0)
        assert result["results"][0]["correct_option_index"] == 1
        assert result["results"][0]["explanation"]
    for rejected in [[], answers[:1], answers + answers[:1], [answers[0], answers[1] | {"selected_option_index": 4}],
                     [answers[0], answers[1] | {"question_id": 100000}]]:
        assert client.post(attempt_path, headers=headers, json={"answers": rejected}).status_code == 422
    with TestClient(create_app(client.app.state.settings)) as restarted:
        assert restarted.get(f"{path}/study", headers=headers).json()["flashcards"][0]["state"] == "known"
    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(QuizAttempt)) == 2
        assert session.scalar(select(func.count()).select_from(AttemptAnswer)) == 4
        assert session.get(Lecture, lecture_id).extracted_text == "Primary keys identify rows."
    assert [event.event_type for event in events] == ["pdf_upload", "ai_generation"]
    assert all(event.success and event.duration_ms >= 0 for event in events)
    assert client.delete(f"/api/v1/courses/{course_id}", headers=headers).status_code == 204
    with Session(engine) as session:
        for model in [Lecture, Summary, Flashcard, FlashcardState, QuizQuestion, QuizAttempt, AttemptAnswer]:
            assert session.scalar(select(func.count()).select_from(model)) == 0


def test_cross_user_ownership(api, lecture):
    client, _, _ = api
    owner, course_id, lecture_id = lecture
    study = client.post(f"/api/v1/lectures/{lecture_id}/generate", headers=owner).json()
    card = study["flashcards"][0]["id"]
    question = study["quiz_questions"][0]["id"]
    other = student(client, "other@example.com")
    assert client.get("/api/v1/courses", headers=other).json() == []
    course_path = f"/api/v1/courses/{course_id}"
    lecture_path = f"/api/v1/lectures/{lecture_id}"
    for method, path, kwargs in [
        ("PATCH", course_path, {"json": {"name": "Other"}}),
        ("DELETE", course_path, {}),
        ("GET", f"{course_path}/lectures", {}),
        ("POST", f"{course_path}/lectures", {"files": {"file": ("other.pdf", PDF)}}),
        ("GET", f"{lecture_path}/study", {}),
        ("POST", f"{lecture_path}/generate", {}),
        ("PATCH", f"/api/v1/flashcards/{card}/state", {"json": {"state": "known"}}),
        ("POST", f"{lecture_path}/attempts", {"json": {"answers": [
            {"question_id": question, "selected_option_index": 1}
        ]}}),
    ]:
        assert client.request(method, path, headers=other, **kwargs).status_code == 404


def fail_with(error):
    def fail(*args, **kwargs):
        raise error
    return fail


def test_pdf_rejections_and_safe_monitoring(api):
    client, engine, events = api
    headers = student(client)
    course_id = course(client, headers)
    overrides = client.app.dependency_overrides
    limit = client.app.state.settings.max_pdf_size_bytes
    assert upload(client, headers, course_id, filename="not.txt").status_code == 415
    assert upload(client, headers, course_id, b"not a PDF").status_code == 415
    assert upload(client, headers, course_id, PDF + b"x" * limit).status_code == 413
    assert upload(client, headers, course_id, PDF + b"x" * (limit + 70_000)).status_code == 413
    for extractor, status, code in [
        (lambda data: "  ", 422, "INVALID_PDF"),
        (lambda data: "a" * 100_001, 422, "EXTRACTION_LIMIT_EXCEEDED"),
        (fail_with(InvalidPDF("private text")), 422, "INVALID_PDF"),
        (fail_with(RuntimeError("private text")), 503, "PDF_SERVICE_FAILURE"),
    ]:
        overrides[get_pdf_extractor] = lambda: extractor
        response = upload(client, headers, course_id)
        assert response.status_code == status and response.json()["error"]["code"] == code
    del overrides[get_pdf_extractor]
    assert upload(client, headers, course_id).json()["error"]["code"] == "PDF_SERVICE_UNAVAILABLE"
    assert len(events) >= 8 and not any(event.success for event in events)
    assert "private text" not in str(events)
    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(Lecture)) == 0
    overrides[get_event_sink] = lambda: fail_with(RuntimeError("private sink detail"))
    overrides[get_pdf_extractor] = lambda: lambda data: "Text"
    assert upload(client, headers, course_id).status_code == 201


def test_generation_failure_and_retry(api, lecture, monkeypatch):
    client, engine, events = api
    headers, _, lecture_id = lecture
    path = f"/api/v1/lectures/{lecture_id}"
    invalid = deepcopy(MATERIALS)
    invalid["quiz_questions"][0]["options"][0] = "  "
    for generator, status, code in [
        (lambda *args, **kwargs: invalid, 502, "AI_PROVIDER_FAILURE"),
        (fail_with(AIProviderFailure("private provider details")), 502, "AI_PROVIDER_FAILURE"),
        (fail_with(AITimeout()), 504, "AI_TIMEOUT"),
    ]:
        client.app.dependency_overrides[get_ai_generator] = lambda: generator
        response = client.post(f"{path}/generate", headers=headers)
        assert response.status_code == status and response.json()["error"]["code"] == code
        assert client.get(f"{path}/study", headers=headers).status_code == 404
    del client.app.dependency_overrides[get_ai_generator]
    assert client.post(f"{path}/generate", headers=headers).json()["error"]["code"] == "AI_SERVICE_UNAVAILABLE"
    assert len(events) == 4 and "private provider details" not in str(events)

    client.app.dependency_overrides[get_ai_generator] = lambda: lambda *args, **kwargs: MATERIALS
    original = study_service.persist_materials

    def rollback_after_flush(*args):
        original(*args)
        raise RuntimeError("private database detail")

    with monkeypatch.context() as patch:
        patch.setattr(study_service, "persist_materials", rollback_after_flush)
        response = client.post(f"{path}/generate", headers=headers)
        assert response.status_code == 500
        assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    with Session(engine) as session:
        assert session.get(Lecture, lecture_id) is not None
        assert session.scalar(select(func.count()).select_from(Summary)) == 0
        assert session.scalar(select(func.count()).select_from(Flashcard)) == 0
        assert session.scalar(select(func.count()).select_from(QuizQuestion)) == 0
    assert client.post(f"{path}/generate", headers=headers).status_code == 200


def test_concurrent_generation(api, lecture):
    client, _, _ = api
    headers, _, lecture_id = lecture
    path = f"/api/v1/lectures/{lecture_id}/generate"
    entered, release = Event(), Event()
    calls = []

    def generate(*args, **kwargs):
        calls.append(1)
        entered.set()
        assert release.wait(5)
        return MATERIALS

    # A second app represents another worker with a separate executor/connection pool.
    client.app.dependency_overrides[get_ai_generator] = lambda: generate
    with TestClient(create_app(client.app.state.settings)) as second, ThreadPoolExecutor(1) as pool:
        second.app.dependency_overrides[get_ai_generator] = lambda: generate
        pending = pool.submit(client.post, path, headers=headers)
        try:
            assert entered.wait(5)
            response = second.post(path, headers=headers)
            assert response.status_code == 409 and response.json()["error"]["code"] == "GENERATION_IN_PROGRESS"
        finally:
            release.set()
        assert pending.result(timeout=5).status_code == 200
        assert second.post(path, headers=headers).status_code == 200
    assert calls == [1]


def test_database_rejects_invalid_options_and_cross_lecture_answer(api, lecture):
    client, engine, _ = api
    headers, course_id, lecture_id = lecture
    other = upload(client, headers, course_id).json()["id"]
    for options in [{}, ["A", "B", "C"], ["A", "B", "C", 3], ["A", "B", "C", " \t"]]:
        with Session(engine) as session, pytest.raises(IntegrityError):
            session.add(QuizQuestion(
                lecture_id=lecture_id, question="Question", explanation="Explanation",
                options=options, correct_option_index=0,
            ))
            session.commit()
    with Session(engine) as session, pytest.raises(IntegrityError):
        question = QuizQuestion(
            lecture_id=other, question="Question", explanation="Explanation",
            options=["A", "B", "C", "D"], correct_option_index=0,
        )
        attempt = QuizAttempt(lecture_id=lecture_id, score=0, total_questions=1)
        session.add_all([attempt, question])
        session.flush()
        session.add(AttemptAnswer(
            lecture_id=lecture_id, attempt_id=attempt.id, question_id=question.id,
            selected_option_index=0, is_correct=True,
        ))
        session.commit()


def test_request_deadline_holds_lock_until_adapter_returns(api, lecture):
    client, engine, _ = api
    headers, _, lecture_id = lecture
    path = f"/api/v1/lectures/{lecture_id}/generate"
    entered, release, reported = Event(), Event(), Event()
    settings = client.app.state.settings.model_copy(update={"ai_generation_timeout_seconds": 0.25})

    def slow_adapter(*args, **kwargs):
        entered.set()
        assert release.wait(5)
        return MATERIALS

    def record(event):
        if event.error_code == "AI_TIMEOUT":
            reported.set()

    with TestClient(create_app(settings)) as short:
        short.app.dependency_overrides[get_ai_generator] = lambda: slow_adapter
        short.app.dependency_overrides[get_event_sink] = lambda: record
        try:
            result = short.post(path, headers=headers)
            assert result.status_code == 504 and entered.is_set()
            assert client.post(path, headers=headers).status_code == 409
        finally:
            release.set()
        assert reported.wait(5)
    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(Summary)) == 0


def test_unrelated_question_is_rejected(api, lecture):
    client, engine, _ = api
    headers, course_id, lecture_id = lecture
    path = f"/api/v1/lectures/{lecture_id}"
    attempt_path = f"{path}/attempts"
    answers = [{"question_id": 1, "selected_option_index": 0}]
    assert client.post(attempt_path, headers=headers, json={"answers": answers}).status_code == 404
    first = client.post(f"{path}/generate", headers=headers).json()["quiz_questions"]
    other = upload(client, headers, course_id).json()["id"]
    second = client.post(f"/api/v1/lectures/{other}/generate", headers=headers).json()["quiz_questions"]
    answers = [
        {"question_id": first[0]["id"], "selected_option_index": 0},
        {"question_id": second[0]["id"], "selected_option_index": 0},
    ]
    assert client.post(attempt_path, headers=headers, json={"answers": answers}).status_code == 422
    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(QuizAttempt)) == 0
