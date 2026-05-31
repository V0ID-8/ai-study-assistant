"""
API routes for flashcard decks: generation, manual editing, and review.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.models.flashcard import Deck, Flashcard
from app.schemas.flashcard import (
    DeckResponse,
    FlashcardCreate,
    FlashcardResponse,
    FlashcardUpdate,
    ReviewGrade,
)
from app.services.flashcard_generator import generate_flashcards
from app.services.spaced_repetition import schedule_review

router = APIRouter(tags=["Flashcards"])

# Maps a friendly review grade to an SM-2 quality score (0-5).
GRADE_TO_QUALITY = {"again": 1, "hard": 3, "good": 4, "easy": 5}


@router.post("/documents/{document_id}/flashcards", response_model=DeckResponse)
def create_deck(
    document_id: int,
    num_cards: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    """Generate a flashcard deck from a document and store it."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        generated = generate_flashcards(document.content, num_cards)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Flashcard generation failed: {exc}. Is Ollama running?",
        )

    deck = Deck(document_id=document_id, title=document.title)
    db.add(deck)
    db.flush()

    for card in generated.cards:
        db.add(Flashcard(deck_id=deck.id, front=card.front, back=card.back))

    db.commit()
    db.refresh(deck)
    return deck


@router.get("/decks/{deck_id}", response_model=DeckResponse)
def get_deck(deck_id: int, db: Session = Depends(get_db)):
    """Return a deck and all of its cards."""
    deck = db.query(Deck).filter(Deck.id == deck_id).first()
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    return deck


@router.post("/decks/{deck_id}/flashcards", response_model=FlashcardResponse, status_code=201)
def add_flashcard(deck_id: int, payload: FlashcardCreate, db: Session = Depends(get_db)):
    """Manually add a card to a deck."""
    deck = db.query(Deck).filter(Deck.id == deck_id).first()
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")

    card = Flashcard(deck_id=deck_id, front=payload.front, back=payload.back)
    db.add(card)
    db.commit()
    db.refresh(card)
    return card


@router.patch("/flashcards/{card_id}", response_model=FlashcardResponse)
def update_flashcard(card_id: int, payload: FlashcardUpdate, db: Session = Depends(get_db)):
    """Manually edit a card's front and/or back."""
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if card is None:
        raise HTTPException(status_code=404, detail="Flashcard not found")

    if payload.front is not None:
        card.front = payload.front
    if payload.back is not None:
        card.back = payload.back

    db.commit()
    db.refresh(card)
    return card


@router.delete("/flashcards/{card_id}", status_code=204)
def delete_flashcard(card_id: int, db: Session = Depends(get_db)):
    """Delete a single card from its deck."""
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if card is None:
        raise HTTPException(status_code=404, detail="Flashcard not found")

    db.delete(card)
    db.commit()
    return None


@router.get("/decks/{deck_id}/review", response_model=list[FlashcardResponse])
def get_due_cards(deck_id: int, db: Session = Depends(get_db)):
    """Return the cards in a deck that are due for review now."""
    deck = db.query(Deck).filter(Deck.id == deck_id).first()
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")

    now = datetime.now(timezone.utc)
    return (
        db.query(Flashcard)
        .filter(Flashcard.deck_id == deck_id, Flashcard.due_date <= now)
        .order_by(Flashcard.due_date)
        .all()
    )


@router.post("/flashcards/{card_id}/review", response_model=FlashcardResponse)
def review_flashcard(card_id: int, grade: ReviewGrade, db: Session = Depends(get_db)):
    """Record a review for a card and reschedule it with SM-2."""
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if card is None:
        raise HTTPException(status_code=404, detail="Flashcard not found")

    quality = GRADE_TO_QUALITY[grade.value]
    ease_factor, interval, repetitions, due_date = schedule_review(
        card.ease_factor, card.interval, card.repetitions, quality
    )

    card.ease_factor = ease_factor
    card.interval = interval
    card.repetitions = repetitions
    card.due_date = due_date

    db.commit()
    db.refresh(card)
    return card