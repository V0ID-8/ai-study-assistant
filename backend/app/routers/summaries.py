"""
API route for summarizing a stored document.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.schemas.summary import SummaryLength, SummaryResponse
from app.services.summarizer import summarize_text

router = APIRouter(tags=["Summaries"])


@router.post("/documents/{document_id}/summarize", response_model=SummaryResponse)
def summarize_document(
    document_id: int,
    length: SummaryLength = SummaryLength.medium,
    db: Session = Depends(get_db),
):
    """Generate a summary of a stored document at the requested length."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        summary = summarize_text(document.content, length.value)
    except Exception as exc:
        # The usual cause is Ollama not running or the model not pulled.
        raise HTTPException(
            status_code=502,
            detail=f"AI request failed: {exc}. Is Ollama running and the model pulled?",
        )

    return SummaryResponse(document_id=document_id, length=length, summary=summary)