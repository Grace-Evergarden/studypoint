from datetime import datetime

from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint,
    Index, String, Text, UniqueConstraint, func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email <> '' AND email = lower(btrim(email))", name="normalized_email"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Course(Base):
    __tablename__ = "courses"
    __table_args__ = (CheckConstraint("btrim(name) <> ''", name="nonempty_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Lecture(Base):
    __tablename__ = "lectures"
    __table_args__ = (
        CheckConstraint("btrim(title) <> ''", name="nonempty_title"),
        CheckConstraint("btrim(original_filename) <> ''", name="nonempty_filename"),
        CheckConstraint("btrim(extracted_text) <> ''", name="nonempty_text"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255))
    original_filename: Mapped[str] = mapped_column(String(255))
    extracted_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Summary(Base):
    __tablename__ = "summaries"
    __table_args__ = (CheckConstraint("btrim(content) <> ''", name="nonempty_content"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    lecture_id: Mapped[int] = mapped_column(ForeignKey("lectures.id", ondelete="CASCADE"), unique=True)
    content: Mapped[str] = mapped_column(Text)


class Flashcard(Base):
    __tablename__ = "flashcards"
    __table_args__ = (
        CheckConstraint("btrim(question) <> ''", name="nonempty_question"),
        CheckConstraint("btrim(answer) <> ''", name="nonempty_answer"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    lecture_id: Mapped[int] = mapped_column(ForeignKey("lectures.id", ondelete="CASCADE"), index=True)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)


class FlashcardState(Base):
    __tablename__ = "flashcard_states"
    __table_args__ = (CheckConstraint("state IN ('known', 'learning')", name="valid_state"),)

    flashcard_id: Mapped[int] = mapped_column(
        ForeignKey("flashcards.id", ondelete="CASCADE"), primary_key=True
    )
    state: Mapped[str] = mapped_column(String(8), server_default="learning")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    __table_args__ = (
        UniqueConstraint("lecture_id", "id"),
        CheckConstraint("btrim(question) <> ''", name="nonempty_question"),
        CheckConstraint("btrim(explanation) <> ''", name="nonempty_explanation"),
        CheckConstraint("correct_option_index BETWEEN 0 AND 3", name="valid_correct_option"),
        CheckConstraint(
            """CASE WHEN jsonb_typeof(options) = 'array' THEN
                jsonb_array_length(options) = 4 AND NOT jsonb_path_exists(
                    options, '$[*] ? (@.type() != "string" || @ like_regex "^\\\\s*$")'
                )
            ELSE false END""",
            name="valid_options",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    lecture_id: Mapped[int] = mapped_column(ForeignKey("lectures.id", ondelete="CASCADE"))
    question: Mapped[str] = mapped_column(Text)
    options: Mapped[list[str]] = mapped_column(JSONB)
    correct_option_index: Mapped[int]
    explanation: Mapped[str] = mapped_column(Text)


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    __table_args__ = (
        UniqueConstraint("lecture_id", "id"),
        CheckConstraint("total_questions > 0 AND score BETWEEN 0 AND total_questions", name="valid_score"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    lecture_id: Mapped[int] = mapped_column(ForeignKey("lectures.id", ondelete="CASCADE"))
    score: Mapped[int]
    total_questions: Mapped[int]
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"
    __table_args__ = (
        ForeignKeyConstraint(
            ["lecture_id", "attempt_id"], ["quiz_attempts.lecture_id", "quiz_attempts.id"],
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["lecture_id", "question_id"], ["quiz_questions.lecture_id", "quiz_questions.id"],
            ondelete="CASCADE",
        ),
        UniqueConstraint("attempt_id", "question_id"),
        Index("ix_attempt_answers_lecture_question", "lecture_id", "question_id"),
        CheckConstraint("selected_option_index BETWEEN 0 AND 3", name="valid_selected_option"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    lecture_id: Mapped[int]
    attempt_id: Mapped[int]
    question_id: Mapped[int]
    selected_option_index: Mapped[int]
    is_correct: Mapped[bool] = mapped_column(Boolean)
