from datetime import datetime, timedelta, timezone
import secrets

from fastapi.testclient import TestClient
import jwt
import pytest
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from app.config import Settings
from app.main import create_app
from app.security import token_subject


def settings(**changes):
    return Settings(_env_file=None, **{
        "database_url": "postgresql+psycopg://localhost/studypoint",
        "jwt_secret_key": secrets.token_hex(32),
        **changes,
    })


@pytest.mark.parametrize("changes", [
    {"database_url": "invalid database URL"},
    {"jwt_secret_key": ""},
    {"cors_allowed_origins": ["*"]},
    {"ai_generation_timeout_seconds": 0},
])
def test_bad_configuration(changes):
    with pytest.raises(ValidationError):
        settings(**changes)


def test_required_configuration(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(ValidationError) as exc:
        Settings(_env_file=None)
    assert {err["loc"] for err in exc.value.errors()} >= {("database_url",), ("jwt_secret_key",)}


def test_startup_health_failure_cors_and_openapi(monkeypatch):
    app = create_app(settings())

    def unavailable():
        raise OperationalError(None, None, Exception("internal database failure"))

    monkeypatch.setattr(app.state.health_engine, "connect", unavailable)
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 503
        assert response.json() == {"status": "unhealthy", "database": "unavailable"}
        for origin, expected in [("http://localhost:5173", 200), ("https://other.example", 400)]:
            response = client.options("/api/v1/courses", headers={
                "Origin": origin, "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "Authorization",
            })
            assert response.status_code == expected
            assert ("access-control-allow-origin" in response.headers) == (expected == 200)
        schema = client.get("/openapi.json").json()
        assert schema["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"
        assert "multipart/form-data" in schema["paths"]["/api/v1/courses/{id}/lectures"]["post"]["requestBody"]["content"]
        assert schema["paths"]["/api/v1/auth/register"]["post"]["responses"]["422"]["content"][
            "application/json"]["schema"]["$ref"].endswith("/ErrorResponse")


@pytest.mark.parametrize("subject", ["0", "01", "-1", "bad", "2147483648"])
def test_bad_token_subject(subject):
    config = settings()
    token = jwt.encode(
        {"sub": subject, "exp": datetime.now(timezone.utc) + timedelta(minutes=1)},
        config.jwt_secret_key.get_secret_value(), algorithm="HS256",
    )
    with pytest.raises(Exception) as exc:
        token_subject(token, config)
    assert exc.value.status_code == 401
