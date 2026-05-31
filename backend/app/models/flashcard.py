"""
Database models for flashcard decks and cards.

A Deck belongs to one Document and holds many Flashcards. Each Flashcard
stores its question/answer plus the spaced-repetition state (SM-2):
ease factor, interval in days, repetition count, and the next due date.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Deck(Base):
    """A set of flashcards generated from a document."""

    __tablename__ = "decks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    title = Column(String(255), nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    flashcards = relationship(
        "Flashcard",
        back_populates="deck",
        cascade="all, delete-orphan",
    )


class Flashcard(Base):
    """A single flashcard with its spaced-repetition state."""

    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)
    deck_id = Column(Integer, ForeignKey("decks.id"), nullable=False)
    front = Column(Text, nullable=False)  # the question or term
    back = Column(Text, nullable=False)   # the answer or definition

    # Spaced repetition (SM-2) state:
    ease_factor = Column(Float, default=2.5, nullable=False)
    interval = Column(Integer, default=0, nullable=False)      # days until next review
    repetitions = Column(Integer, default=0, nullable=False)   # successful reviews in a row
    due_date = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),  # new cards are due immediately
        nullable=False,
    )
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    deck = relationship("Deck", back_populates="flashcards")