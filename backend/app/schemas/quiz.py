"""
Pydantic schemas for the quiz feature.

Two groups live here: schemas that validate the raw JSON coming back from
the model, and schemas that define the API's responses.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class QuestionType(str, Enum):
    """The kind of a single question."""

    mcq = "mcq"
    true_false = "true_false"
    short_answer = "short_answer"


class QuizType(str, Enum):
    """What the client can request. 'mixed' asks for a variety."""

    mcq = "mcq"
    true_false = "true_false"
    short_answer = "short_answer"
    mixed = "mixed"


# ---- Validate the model's raw JSON output ----

class GeneratedQuestion(BaseModel):
    """One question as produced by the model (uses 'type', matching the prompt)."""

    type: QuestionType
    prompt: str
    options: list[str] | None = None
    correct_answer: str
    explanation: str


class GeneratedQuiz(BaseModel):
    """The full object the model must return."""

    questions: list[GeneratedQuestion]


# ---- API responses ----

class QuestionResponse(BaseModel):
    """A stored question returned to the client."""

    id: int
    question_type: QuestionType
    prompt: str
    options: list[str] | None
    correct_answer: str
    explanation: str

    model_config = {"from_attributes": True}


class QuizResponse(BaseModel):
    """A stored quiz with all of its questions."""

    id: int
    document_id: int
    created_at: datetime
    questions: list[QuestionResponse]

    model_config = {"from_attributes": True}


# ---- Scoring ----

class AnswerSubmission(BaseModel):
    """One answer submitted by the student."""

    question_id: int
    answer: str


class QuizSubmission(BaseModel):
    """All answers submitted for a quiz."""

    answers: list[AnswerSubmission]


class QuestionResult(BaseModel):
    """The graded outcome for a single question."""

    question_id: int
    prompt: str
    question_type: QuestionType
    your_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str


class ScoreResponse(BaseModel):
    """The overall result of scoring a quiz."""

    quiz_id: int
    score: int
    total: int
    results: list[QuestionResult]