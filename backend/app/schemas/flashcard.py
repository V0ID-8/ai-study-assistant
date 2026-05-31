"""
Pydantic schemas for the flashcard feature.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel


# ---- Validate the model's raw JSON output ----

class GeneratedCard(BaseModel):
    front: str
    back: str


class GeneratedDeck(BaseModel):
    cards: list[GeneratedCard]


# ---- API responses ----

class FlashcardResponse(BaseModel):
    id: int
    deck_id: int
    front: str
    back: str
    ease_factor: float
    interval: int
    repetitions: int
    due_date: datetime

    model_config = {"from_attributes": True}


class DeckResponse(BaseModel):
    id: int
    document_id: int
    title: str
    created_at: datetime
    flashcards: list[FlashcardResponse]

    model_config = {"from_attributes": True}


# ---- Manual create / edit ----

class FlashcardCreate(BaseModel):
    front: str
    back: str


class FlashcardUpdate(BaseModel):
    front: str | None = None
    back: str | None = None


# ---- Review ----

class ReviewGrade(str, Enum):
    """How well the student recalled a card. Maps to an SM-2 quality score."""

    again = "again"  # forgot
    hard = "hard"
    good = "good"
    easy = "easy"