from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field, StringConstraints

Nonempty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\x00]+$")]
OptionIndex = Annotated[int, Field(strict=True, ge=0, le=3)]
Options = Annotated[list[Nonempty], Field(min_length=4, max_length=4)]
LearningState = Literal["known", "learning"]
NormalizedEmail = Annotated[
    EmailStr, BeforeValidator(lambda value: value.strip().lower() if isinstance(value, str) else value)
]


class Record(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Login(BaseModel):
    email: NormalizedEmail
    password: Annotated[str, Field(min_length=1, max_length=128)]


class Registration(Login):
    password: Annotated[str, Field(min_length=8, max_length=128)]


class Account(Record):
    id: int
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class CourseName(BaseModel):
    name: Annotated[Nonempty, Field(max_length=120)]


class CourseView(Record):
    id: int
    name: str
    created_at: datetime


class LectureView(Record):
    id: int
    course_id: int
    title: str
    original_filename: str
    has_study_materials: bool
    created_at: datetime


class GeneratedCard(BaseModel):
    question: Nonempty
    answer: Nonempty


class GeneratedQuestion(BaseModel):
    question: Nonempty
    options: Options
    correct_option_index: OptionIndex
    explanation: Nonempty


class GeneratedMaterials(BaseModel):
    summary: Nonempty
    flashcards: Annotated[list[GeneratedCard], Field(min_length=1)]
    quiz_questions: Annotated[list[GeneratedQuestion], Field(min_length=1)]


class PublicFlashcard(GeneratedCard):
    id: int
    state: LearningState


class PublicQuestion(Record):
    id: int
    question: str
    options: Options


class StudyView(BaseModel):
    lecture_id: int
    summary: str
    flashcards: list[PublicFlashcard]
    quiz_questions: list[PublicQuestion]


class StateUpdate(BaseModel):
    state: LearningState


class StateView(Record):
    flashcard_id: int
    state: LearningState
    updated_at: datetime


class SubmittedAnswer(BaseModel):
    question_id: Annotated[int, Field(strict=True, gt=0)]
    selected_option_index: OptionIndex


class QuizSubmission(BaseModel):
    answers: Annotated[list[SubmittedAnswer], Field(min_length=1)]


class AnswerResult(SubmittedAnswer):
    correct_option_index: OptionIndex
    is_correct: bool
    explanation: str


class AttemptView(BaseModel):
    attempt_id: int
    score: int
    total_questions: int
    percentage: float
    results: list[AnswerResult]
