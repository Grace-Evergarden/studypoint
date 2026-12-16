import os
from pathlib import Path
import secrets
from uuid import uuid4

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

from app.config import Settings
from app.main import create_app
from app.models import Base
from app.services.ai import get_ai_generator
from app.services.monitoring import get_event_sink
from app.services.pdf import get_pdf_extractor

PDF = b"%PDF-1.7\nmock fixture"
MATERIALS = {
    "summary": "Databases store related information.",
    "flashcards": [{"question": "What identifies a row?", "answer": "A primary key."}],
    "quiz_questions": [
        {"question": "Which key is unique?", "options": ["Foreign", "Primary", "None", "All"],
         "correct_option_index": 1, "explanation": "A primary key is unique."},
        {"question": "Where are rows stored?", "options": ["Table", "Index", "File", "Cache"],
         "correct_option_index": 0, "explanation": "A table contains rows."},
    ],
}


@pytest.fixture(scope="session")
def postgres():
    configured_url = os.getenv("TEST_DATABASE_URL")
    if not configured_url:
        pytest.skip("Set TEST_DATABASE_URL to a dedicated PostgreSQL database ending in _test.")
    admin_url = make_url(configured_url)
    if admin_url.drivername != "postgresql+psycopg" or not (admin_url.database or "").endswith("_test"):
        pytest.fail("TEST_DATABASE_URL must name a dedicated PostgreSQL database ending in _test.")
    name = f"studypoint_pytest_{uuid4().hex}"
    admin = create_engine(admin_url, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    with admin.connect() as connection:
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    test_url = admin_url.set(database=name)
    engine = create_engine(test_url)
    try:
        settings = Settings(
            _env_file=None, database_url=test_url.render_as_string(hide_password=False),
            jwt_secret_key=secrets.token_hex(32),
        )
        config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv("DATABASE_URL", settings.database_url.get_secret_value())
            patch.setenv("JWT_SECRET_KEY", settings.jwt_secret_key.get_secret_value())
            command.upgrade(config, "head")
            command.upgrade(config, "head")
            command.check(config)
        yield settings, engine
    finally:
        engine.dispose()
        with admin.connect() as connection:
            connection.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
        admin.dispose()


@pytest.fixture
def api(postgres):
    settings, engine = postgres
    app = create_app(settings)
    events = []
    app.dependency_overrides.update({
        get_pdf_extractor: lambda: lambda data: "Primary keys identify rows.",
        get_ai_generator: lambda: lambda source, *, timeout_seconds: MATERIALS,
        get_event_sink: lambda: events.append,
    })
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client, engine, events
    tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {tables} RESTART IDENTITY"))


def student(client, email="student@example.com"):
    credentials = {"email": email, "password": "valid-password"}
    response = client.post("/api/v1/auth/register", json=credentials)
    assert response.status_code == 201, response.text
    response = client.post("/api/v1/auth/login", json=credentials)
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def course(client, headers):
    response = client.post("/api/v1/courses", headers=headers, json={"name": "  Databases  "})
    assert response.status_code == 201, response.text
    return response.json()["id"]


def upload(client, headers, course_id, data=PDF, filename="Intro.pdf"):
    return client.post(
        f"/api/v1/courses/{course_id}/lectures", headers=headers,
        files={"file": (filename, data, "application/octet-stream")},
    )


@pytest.fixture
def lecture(api):
    client, _, _ = api
    headers = student(client)
    course_id = course(client, headers)
    response = upload(client, headers, course_id, filename="folder/Intro.pdf")
    assert response.status_code == 201, response.text
    return headers, course_id, response.json()["id"]
