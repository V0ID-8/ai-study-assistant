"""
API routes for generating, reading, and scoring quizzes.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.models.quiz import Question, Quiz
from app.schemas.quiz import (
    QuestionResult,
    QuizResponse,
    QuizSubmission,
    QuizType,
    ScoreResponse,
)
from app.services.grader import grade_answer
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


@router.post("/quizzes/{quiz_id}/score", response_model=ScoreResponse)
def score_quiz(quiz_id: int, submission: QuizSubmission, db: Session = Depends(get_db)):
    """Grade submitted answers against a stored quiz."""
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    # Map question_id -> submitted answer for quick lookup.
    submitted = {a.question_id: a.answer for a in submission.answers}

    results = []
    score = 0
    for question in quiz.questions:
        student_answer = submitted.get(question.id, "")
        is_correct = grade_answer(
            question.question_type,
            question.prompt,
            question.correct_answer,
            student_answer,
        )
        if is_correct:
            score += 1
        results.append(
            QuestionResult(
                question_id=question.id,
                prompt=question.prompt,
                question_type=question.question_type,
                your_answer=student_answer,
                correct_answer=question.correct_answer,
                is_correct=is_correct,
                explanation=question.explanation,
            )
        )

    return ScoreResponse(
        quiz_id=quiz_id,
        score=score,
        total=len(quiz.questions),
        results=results,
    )