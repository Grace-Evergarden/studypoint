from pydantic import BaseModel, model_validator


class Flashcard(BaseModel):
    question: str
    answer: str


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    correct_option_index: int
    explanation: str

    @model_validator(mode="after")
    def validate_quiz_question(self):
        if len(self.options) != 4:
            raise ValueError("A quiz question must have exactly 4 options.")

        if not 0 <= self.correct_option_index < 4:
            raise ValueError("Correct option index must be between 0 and 3.")

        return self


class StudyMaterials(BaseModel):
    summary: str
    flashcards: list[Flashcard]
    quiz_questions: list[QuizQuestion]