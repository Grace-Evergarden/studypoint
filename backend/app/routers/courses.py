from pathlib import PurePath
from time import monotonic
from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy import select

from app.dependencies import Config, DB, OwnedCourse, ResourceId, Student, owned_course
from app.exceptions import APIError, errors
from app.models import Course, Lecture, Summary
from app.schemas import CourseName, CourseView, LectureView
from app.services.monitoring import EventSink, get_event_sink, record_event
from app.services.pdf import PDFExtractor, extract_document, get_pdf_extractor

router = APIRouter(prefix="/courses", responses=errors(401, 422))


@router.get("", response_model=list[CourseView])
def list_courses(session: DB, student: Student):
    return session.scalars(select(Course).where(Course.user_id == student).order_by(Course.id)).all()


@router.post("", status_code=201, response_model=CourseView)
def create_course(body: CourseName, session: DB, student: Student):
    course = Course(user_id=student, name=body.name)
    session.add(course)
    session.commit()
    return course


@router.patch("/{id}", response_model=CourseView, responses=errors(404))
def rename_course(body: CourseName, course: OwnedCourse, session: DB):
    course.name = body.name
    session.commit()
    return course


@router.delete("/{id}", status_code=204, responses=errors(404))
def delete_course(course: OwnedCourse, session: DB):
    session.delete(course)
    session.commit()


def lecture_view(lecture: Lecture, has_materials: bool) -> LectureView:
    return LectureView(
        id=lecture.id, course_id=lecture.course_id, title=lecture.title,
        original_filename=lecture.original_filename, created_at=lecture.created_at,
        has_study_materials=has_materials,
    )


@router.get("/{id}/lectures", response_model=list[LectureView], responses=errors(404))
def list_lectures(course: OwnedCourse, session: DB):
    rows = session.execute(
        select(Lecture, Summary.id.is_not(None)).outerjoin(Summary)
        .where(Lecture.course_id == course.id).order_by(Lecture.id)
    )
    return [lecture_view(lecture, has_materials) for lecture, has_materials in rows]


def pdf_filename(file: UploadFile) -> str:
    basename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    basename = "".join(character for character in basename if character.isprintable()).strip()
    if not basename.lower().endswith(".pdf") or not basename[:-4].strip():
        raise APIError(415, "UNSUPPORTED_FILE_TYPE", "Upload a PDF file.")
    return basename[:-4][:251].strip() + basename[-4:]


@router.post(
    "/{id}/lectures", status_code=201, response_model=LectureView,
    responses=errors(400, 404, 413, 415, 503),
)
def upload_lecture(
    id: ResourceId, session: DB, student: Student, settings: Config,
    file: Annotated[UploadFile, File()],
    extractor: Annotated[PDFExtractor, Depends(get_pdf_extractor)],
    sink: Annotated[EventSink, Depends(get_event_sink)],
):
    start = monotonic()
    failure = "INTERNAL_ERROR"
    try:
        owned_course(id, session, student)
        session.rollback()
        filename = pdf_filename(file)
        data = file.file.read(settings.max_pdf_size_bytes + 1)
        if len(data) > settings.max_pdf_size_bytes:
            raise APIError(413, "PDF_TOO_LARGE", "PDF exceeds the upload size limit.")
        if not data.startswith(b"%PDF-"):
            raise APIError(415, "UNSUPPORTED_FILE_TYPE", "Upload a PDF file.")
        extracted = extract_document(extractor, data, settings.max_extracted_text_chars)
        course_id = session.scalar(
            select(Course.id).where(Course.id == id, Course.user_id == student)
            .with_for_update(read=True, key_share=True)
        )
        if course_id is None:
            raise APIError(404, "COURSE_NOT_FOUND", "Course not found.")
        lecture = Lecture(
            course_id=course_id, title=PurePath(filename).stem.strip(),
            original_filename=filename, extracted_text=extracted,
        )
        session.add(lecture)
        session.commit()
        failure = None
        return lecture_view(lecture, False)
    except APIError as exc:
        failure = exc.code
        raise
    finally:
        record_event(
            sink, "pdf_upload", failure is None, duration_ms=(monotonic() - start) * 1000,
            error_code=failure,
        )
