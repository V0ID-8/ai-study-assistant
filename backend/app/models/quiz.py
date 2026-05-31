"""
Database models for quizzes and their questions.

A Quiz belongs to one Document and contains many Questions. Each Question
stores its type, the prompt, optional multiple-choice options (as JSON),
the correct answer, and an explanation.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Quiz(Base):
    """A set of questions generated from a document."""

    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Deleting a quiz also deletes its questions.
    questions = relationship(
        "Question",
        back_populates="quiz",
        cascade="all, delete-orphan",
    )


class Question(Base):
    """A single question belonging to a quiz."""

    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False)
    question_type = Column(String(20), nullable=False)  # mcq, true_false, short_answer
    prompt = Column(Text, nullable=False)
    options = Column(JSON, nullable=True)  # list of choices for mcq/true_false
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)

    quiz = relationship("Quiz", back_populates="questions")