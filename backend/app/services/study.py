from concurrent.futures import ThreadPoolExecutor, TimeoutError
from threading import BoundedSemaphore
from time import monotonic

from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.exceptions import APIError
from app.models import Course, Flashcard, FlashcardState, Lecture, QuizQuestion, Summary
from app.schemas import GeneratedMaterials, PublicFlashcard, PublicQuestion, StudyView
from app.services.ai import AIProviderFailure, AITimeout, AIUnavailable
from app.services.monitoring import record_event

LOCK_NAMESPACE = 0x53545054


def read_study(session: Session, lecture_id: int) -> StudyView | None:
    summary = session.scalar(select(Summary.content).where(Summary.lecture_id == lecture_id))
    if summary is None:
        return None
    cards = session.execute(
        select(Flashcard, FlashcardState.state).join(FlashcardState)
        .where(Flashcard.lecture_id == lecture_id).order_by(Flashcard.id)
    )
    return StudyView(
        lecture_id=lecture_id,
        summary=summary,
        flashcards=[
            PublicFlashcard(id=card.id, question=card.question, answer=card.answer, state=state)
            for card, state in cards
        ],
        quiz_questions=[
            PublicQuestion.model_validate(question) for question in quiz_questions(session, lecture_id)
        ],
    )


def quiz_questions(session: Session, lecture_id: int):
    return session.scalars(
        select(QuizQuestion).where(QuizQuestion.lecture_id == lecture_id).order_by(QuizQuestion.id)
    ).all()


def timeout_error() -> APIError:
    return APIError(504, "AI_TIMEOUT", "Study generation timed out.")


def invoke_generator(generator, lecture_text, deadline, sink) -> GeneratedMaterials:
    start = monotonic()
    remaining = deadline - start
    if remaining <= 0:
        raise timeout_error()
    failure = None
    try:
        output = generator(lecture_text, timeout_seconds=remaining)
        if monotonic() >= deadline:
            raise AITimeout
        if isinstance(output, GeneratedMaterials):
            output = output.model_dump()
        return GeneratedMaterials.model_validate(output)
    except AIUnavailable:
        failure = "AI_SERVICE_UNAVAILABLE"
        raise APIError(503, failure, "AI generation is unavailable.") from None
    except (AITimeout, TimeoutError):
        failure = "AI_TIMEOUT"
        raise timeout_error() from None
    except (AIProviderFailure, ValidationError):
        failure = "AI_PROVIDER_FAILURE"
        raise APIError(502, failure, "AI provider returned no usable study materials.") from None
    except Exception:
        failure = "AI_PROVIDER_FAILURE"
        raise APIError(502, failure, "AI generation failed.") from None
    finally:
        if failure != "AI_SERVICE_UNAVAILABLE":
            record_event(
                sink, "ai_generation", failure is None, duration_ms=(monotonic() - start) * 1000,
                error_code=failure,
            )


def lock_owned_lecture(session: Session, lecture_id: int, student: int) -> Lecture:
    lecture = session.scalar(
        select(Lecture).join(Course)
        .where(Lecture.id == lecture_id, Course.user_id == student)
        .with_for_update(of=Lecture)
    )
    if lecture is None:
        raise APIError(404, "LECTURE_NOT_FOUND", "Lecture not found.")
    return lecture


def persist_materials(session: Session, lecture_id: int, materials: GeneratedMaterials) -> None:
    session.add(Summary(lecture_id=lecture_id, content=materials.summary))
    cards = [Flashcard(lecture_id=lecture_id, **card.model_dump()) for card in materials.flashcards]
    session.add_all(cards)
    session.flush()
    session.add_all(FlashcardState(flashcard_id=card.id) for card in cards)
    session.add_all(
        QuizQuestion(lecture_id=lecture_id, **question.model_dump())
        for question in materials.quiz_questions
    )
    session.flush()


class StudyGeneration:
    def __init__(self, engine, dedicated_engine, workers: int = 4):
        self.engine = engine
        self.dedicated_engine = dedicated_engine
        self.executor = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="studypoint-ai")
        self.capacity = BoundedSemaphore(workers)

    def close(self) -> None:
        self.executor.shutdown(wait=False, cancel_futures=True)

    def generate(self, lecture_id, student, generator, sink, timeout):
        if not self.capacity.acquire(blocking=False):
            raise APIError(503, "GENERATION_BUSY", "Study generation is busy. Try again later.")
        deadline = monotonic() + timeout
        try:
            future = self.executor.submit(
                self._generate, lecture_id, student, generator, sink, deadline
            )
        except BaseException:
            self.capacity.release()
            raise
        future.add_done_callback(lambda finished: self.capacity.release())
        try:
            return future.result(timeout=max(0, deadline - monotonic()))
        except TimeoutError:
            raise timeout_error() from None

    def _generate(self, lecture_id, student, generator, sink, deadline):
        # Closing this non-pooled connection releases the session-level advisory lock.
        with self.dedicated_engine.connect().execution_options(isolation_level="AUTOCOMMIT") as lock:
            acquired = lock.scalar(
                text("SELECT pg_try_advisory_lock(:namespace, :lecture)"),
                {"namespace": LOCK_NAMESPACE, "lecture": lecture_id},
            )
            if not acquired:
                raise APIError(409, "GENERATION_IN_PROGRESS", "Study generation is already in progress.")

            with Session(self.engine) as session:
                lecture = lock_owned_lecture(session, lecture_id, student)
                existing = read_study(session, lecture_id)
                if existing is not None:
                    return existing
                lecture_text = lecture.extracted_text
                session.rollback()

                materials = invoke_generator(generator, lecture_text, deadline, sink)
                with session.begin():
                    lock_owned_lecture(session, lecture_id, student)
                    if monotonic() >= deadline:
                        raise timeout_error()
                    persist_materials(session, lecture_id, materials)
                    return read_study(session, lecture_id)
