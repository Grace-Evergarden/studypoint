from typing import Protocol

from app.schemas import GeneratedMaterials


class AIUnavailable(Exception):
    """No provider adapter is configured."""


class AIProviderFailure(Exception):
    """The provider failed or returned an invalid response."""


class AITimeout(Exception):
    """The adapter used its total time budget."""


class AIGenerator(Protocol):
    def __call__(
        self, lecture_text: str, *, timeout_seconds: float
    ) -> GeneratedMaterials | dict: ...


def generate_study_materials(lecture_text: str, *, timeout_seconds: float) -> GeneratedMaterials:
    raise AIUnavailable


def get_ai_generator() -> AIGenerator:
    return generate_study_materials
