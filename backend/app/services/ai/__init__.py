import os
from functools import partial
from typing import Protocol

from openai import APITimeoutError, OpenAI

from app.dependencies import Config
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


def generate_study_materials(
    lecture_text: str, *, timeout_seconds: float, api_key: str | None = None,
    model: str | None = None,
) -> GeneratedMaterials:
    from . import service

    if api_key is None:
        api_key = os.getenv("OPENAI_API_KEY")
        model = model or os.getenv("OPENAI_MODEL")
    if not api_key or not api_key.strip():
        raise AIUnavailable
    if timeout_seconds <= 0:
        raise AITimeout

    try:
        with OpenAI(api_key=api_key, timeout=timeout_seconds, max_retries=0) as provider:
            result = service.generate_study_materials(
                lecture_text, provider=provider, model=model or service.MODEL
            )
            return GeneratedMaterials.model_validate(result.model_dump())
    except Exception as error:
        if isinstance(error, (APITimeoutError, TimeoutError)) or isinstance(
            error.__cause__, APITimeoutError
        ):
            raise AITimeout from error
        raise AIProviderFailure from error


def get_ai_generator(settings: Config) -> AIGenerator:
    key = settings.openai_api_key
    return partial(
        generate_study_materials, api_key=key.get_secret_value() if key else "",
        model=settings.openai_model,
    )
