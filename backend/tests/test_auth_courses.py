from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from conftest import course, student


def test_registration_login_and_tokens(api):
    client, engine, events = api
    assert client.get("/api/v1/health").json() == {"status": "healthy", "database": "healthy"}
    register = "/api/v1/auth/register"
    login = "/api/v1/auth/login"
    body = {"email": " Student@Example.Com ", "password": "secure-password"}
    response = client.post(register, json=body)
    assert response.status_code == 201
    assert response.json()["email"] == "student@example.com"
    assert set(response.json()) == {"id", "email", "created_at"}
    with Session(engine) as session:
        assert session.scalar(select(User.password_hash)).startswith("$argon2id$")
    assert client.post(register, json=body).status_code == 409
    for changes in [{"email": "bad"}, {"password": "short"}, {"password": "x" * 129}]:
        response = client.post(register, json=body | changes)
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "INVALID_REQUEST"
    response = client.post(login, json=body)
    assert response.status_code == 200
    assert response.json()["expires_in"] == 3600
    known = client.post(login, json=body | {"password": "incorrect"})
    unknown = client.post(login, json=body | {"email": "unknown@example.com"})
    assert known.status_code == unknown.status_code == 401
    assert known.json() == unknown.json()
    assert len(events) == 2 and events[0].account_key != events[1].account_key
    assert all(event.event_type == "login_failure" and event.occurred_at.utcoffset() == timedelta(0)
               for event in events)
    assert "example.com" not in str(events) and "incorrect" not in str(events)
    secret = client.app.state.settings.jwt_secret_key.get_secret_value()
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(seconds=1)}, secret, algorithm="HS256"
    )
    for headers in [{}, {"Authorization": "Bearer invalid"}, {"Authorization": f"Bearer {expired}"}]:
        rejected = client.get("/api/v1/courses", headers=headers)
        assert rejected.status_code == 401
        assert rejected.headers["WWW-Authenticate"] == "Bearer"


def test_concurrent_registration(api):
    client, _, _ = api
    body = {"email": "race@example.com", "password": "secure-password"}
    with ThreadPoolExecutor(max_workers=2) as executor:
        outcomes = executor.map(lambda _: client.post("/api/v1/auth/register", json=body).status_code,
                                range(2))
        assert sorted(outcomes) == [201, 409]


def test_course_crud(api):
    client, _, _ = api
    headers = student(client)
    course_id = course(client, headers)
    path = f"/api/v1/courses/{course_id}"
    assert client.get("/api/v1/courses", headers=headers).json()[0]["name"] == "Databases"
    for name in ["   ", "x" * 121, "\x00"]:
        assert client.patch(path, headers=headers, json={"name": name}).status_code == 422
    response = client.patch(path, headers=headers, json={"name": " Advanced "})
    assert response.status_code == 200 and response.json()["name"] == "Advanced"
    response = client.delete(path, headers=headers)
    assert response.status_code == 204 and not response.content
    assert client.get("/api/v1/courses", headers=headers).json() == []
