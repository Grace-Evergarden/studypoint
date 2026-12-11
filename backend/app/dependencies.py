from typing import Annotated

from fastapi import Depends, Path, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.exceptions import APIError
from app.models import Course, Flashcard, Lecture, User
from app.security import token_subject, unauthorized

bearer = HTTPBearer(auto_error=False)


def get_session(request: Request):
    with Session(request.app.state.engine, expire_on_commit=False) as session:
        yield session


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


DB = Annotated[Session, Depends(get_session)]
Config = Annotated[Settings, Depends(get_settings)]


def current_user(
    session: DB, settings: Config,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> int:
    if not credentials:
        raise unauthorized()
    user_id = token_subject(credentials.credentials, settings)
    if session.get(User, user_id) is None:
        raise unauthorized()
    return user_id


Student = Annotated[int, Depends(current_user)]
ResourceId = Annotated[int, Path(ge=1, le=2_147_483_647)]


def owned_course(id: ResourceId, session: DB, student: Student) -> Course:
    course = session.scalar(select(Course).where(Course.id == id, Course.user_id == student))
    if course is None:
        raise APIError(404, "COURSE_NOT_FOUND", "Course not found.")
    return course


def owned_lecture(id: ResourceId, session: DB, student: Student) -> Lecture:
    lecture = session.scalar(
        select(Lecture).join(Course).where(Lecture.id == id, Course.user_id == student)
    )
    if lecture is None:
        raise APIError(404, "LECTURE_NOT_FOUND", "Lecture not found.")
    return lecture


def owned_flashcard(id: ResourceId, session: DB, student: Student) -> Flashcard:
    card = session.scalar(
        select(Flashcard).join(Lecture).join(Course)
        .where(Flashcard.id == id, Course.user_id == student)
    )
    if card is None:
        raise APIError(404, "FLASHCARD_NOT_FOUND", "Flashcard not found.")
    return card


OwnedCourse = Annotated[Course, Depends(owned_course)]
OwnedLecture = Annotated[Lecture, Depends(owned_lecture)]
OwnedFlashcard = Annotated[Flashcard, Depends(owned_flashcard)]
