from typing import Literal

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


class Health(BaseModel):
    status: Literal["healthy", "unhealthy"]
    database: Literal["healthy", "unavailable"]


@router.get("/health", response_model=Health, responses={503: {"model": Health}})
def health(request: Request, response: Response):
    try:
        with request.app.state.health_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = 503
        return Health(status="unhealthy", database="unavailable")
    return Health(status="healthy", database="healthy")
