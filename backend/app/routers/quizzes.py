"""
API routes for generating and reading quizzes.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.models.quiz import Question, Quiz
from app.schemas.quiz import QuizResponse, QuizType
from app.services.quiz_generator import generate_quiz

router = APIRouter(tags=["Quizzes"])


@router.post("/documents/{document_id}/quiz", response_model=QuizResponse)
def create_quiz(
    document_id: int,
    num_questions: int = Query(3, ge=1, le=10),
    question_type: QuizType = QuizType.mixed,
    db: Session = Depends(get_db),
):
    """Generate a quiz from a document and store it."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        generated = generate_quiz(document.content, num_questions, question_type.value)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Quiz generation failed: {exc}. Is Ollama running?",
        )

    # Save the quiz, then its questions.
    quiz = Quiz(document_id=document_id)
    db.add(quiz)
    db.flush()  # assigns quiz.id without committing yet

    for q in generated.questions:
        db.add(
            Question(
                quiz_id=quiz.id,
                question_type=q.type.value,
                prompt=q.prompt,
                options=q.options,
                correct_answer=q.correct_answer,
                explanation=q.explanation,
            )
        )

    db.commit()
    db.refresh(quiz)
    return quiz


@router.get("/quizzes/{quiz_id}", response_model=QuizResponse)
def get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    """Return a stored quiz and all of its questions."""
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz