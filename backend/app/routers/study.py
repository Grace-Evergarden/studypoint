from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.dependencies import Config, DB, OwnedFlashcard, OwnedLecture, Student
from app.exceptions import APIError, errors
from app.models import AttemptAnswer, FlashcardState, QuizAttempt
from app.schemas import AnswerResult, AttemptView, QuizSubmission, StateUpdate, StateView, StudyView
from app.services.ai import AIGenerator, get_ai_generator
from app.services.monitoring import EventSink, get_event_sink
from app.services.study import lock_owned_lecture, quiz_questions, read_study

router = APIRouter(responses=errors(401, 404, 422))


@router.get("/lectures/{id}/study", response_model=StudyView)
def get_study(lecture: OwnedLecture, session: DB):
    study = read_study(session, lecture.id)
    if study is None:
        raise APIError(404, "STUDY_MATERIALS_NOT_FOUND", "Study materials have not been generated.")
    return study


@router.post(
    "/lectures/{id}/generate", response_model=StudyView, responses=errors(409, 502, 503, 504)
)
def generate(
    request: Request, lecture: OwnedLecture, session: DB, student: Student, settings: Config,
    generator: Annotated[AIGenerator, Depends(get_ai_generator)],
    sink: Annotated[EventSink, Depends(get_event_sink)],
):
    lecture_id = lecture.id
    existing = read_study(session, lecture_id)
    if existing is not None:
        return existing
    session.rollback()
    return request.app.state.study_generation.generate(
        lecture_id, student, generator, sink, settings.ai_generation_timeout_seconds
    )


@router.patch("/flashcards/{id}/state", response_model=StateView)
def update_state(body: StateUpdate, card: OwnedFlashcard, session: DB):
    state = session.get(FlashcardState, card.id)
    if state is None:
        raise APIError(404, "FLASHCARD_NOT_FOUND", "Flashcard not found.")
    state.state = body.state
    state.updated_at = datetime.now(timezone.utc)
    session.commit()
    return state


@router.post("/lectures/{id}/attempts", status_code=201, response_model=AttemptView)
def submit_attempt(body: QuizSubmission, lecture: OwnedLecture, session: DB, student: Student):
    lecture_id = lecture.id
    lock_owned_lecture(session, lecture_id, student)
    questions = quiz_questions(session, lecture_id)
    if not questions:
        raise APIError(404, "STUDY_MATERIALS_NOT_FOUND", "Quiz questions have not been generated.")

    selections = {answer.question_id: answer.selected_option_index for answer in body.answers}
    if len(selections) != len(body.answers) or selections.keys() != {q.id for q in questions}:
        raise APIError(422, "INVALID_QUIZ_ANSWERS", "Submit one answer for each quiz question.")

    results = [
        AnswerResult(
            question_id=q.id, selected_option_index=selections[q.id],
            correct_option_index=q.correct_option_index,
            is_correct=selections[q.id] == q.correct_option_index, explanation=q.explanation,
        )
        for q in questions
    ]
    score = sum(result.is_correct for result in results)
    attempt = QuizAttempt(lecture_id=lecture_id, score=score, total_questions=len(results))
    session.add(attempt)
    session.flush()
    session.add_all(
        AttemptAnswer(
            lecture_id=lecture_id, attempt_id=attempt.id, question_id=result.question_id,
            selected_option_index=result.selected_option_index, is_correct=result.is_correct,
        )
        for result in results
    )
    session.commit()
    return AttemptView(
        attempt_id=attempt.id, score=score, total_questions=len(results),
        percentage=100.0 * score / len(results), results=results,
    )
