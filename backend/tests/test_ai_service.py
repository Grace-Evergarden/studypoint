
import pytest
from unittest.mock import MagicMock, patch

from openai import OpenAIError

from app.services.ai.service import (
    AIGenerationError,
    generate_study_materials,
)
from app.services.ai.schemas import (
    StudyMaterials,
    Flashcard,
    QuizQuestion,
)


def test_empty_lecture_text_is_rejected():
    with pytest.raises(AIGenerationError, match="cannot be empty"):
        generate_study_materials("")


def test_whitespace_lecture_text_is_rejected():
    with pytest.raises(AIGenerationError, match="cannot be empty"):
        generate_study_materials("   ")


@patch("app.services.ai.service.client")
def test_successful_study_material_generation(mock_client):
    expected_materials = StudyMaterials(
        summary="Introduction to Python.",
        flashcards=[
            Flashcard(
                question="What is Python?",
                answer="A programming language."
            )
        ],
        quiz_questions=[
            QuizQuestion(
                question="Is Python interpreted?",
                options=["Yes", "No", "Sometimes", "None"],
                correct_option_index=0,
                explanation="Python is commonly described as interpreted."
            )
        ]
    )

    mock_message = MagicMock()
    mock_message.parsed = expected_materials
    mock_message.refusal = None

    mock_completion = MagicMock()
    mock_completion.choices = [
        MagicMock(message=mock_message)
    ]

    mock_client.chat.completions.parse.return_value = mock_completion

    result = generate_study_materials("Python introduction lecture")

    assert result == expected_materials
    mock_client.chat.completions.parse.assert_called_once()


@patch("app.services.ai.service.client")
def test_openai_error_is_handled(mock_client):
    mock_client.chat.completions.parse.side_effect = OpenAIError(
        "Simulated API failure"
    )

    with pytest.raises(
        AIGenerationError,
        match="Failed to generate study materials"
    ):
        generate_study_materials("Python introduction lecture")
