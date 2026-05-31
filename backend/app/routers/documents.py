"""
API routes for managing study documents.

These endpoints create new documents and read existing ones, using the
get_db dependency to obtain a database session per request.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentCreate, DocumentResponse

# All routes here live under /documents and are grouped under the
# "Documents" tag in the auto-generated API docs.
router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/", response_model=DocumentResponse, status_code=201)
def create_document(payload: DocumentCreate, db: Session = Depends(get_db)):
    """Create and store a new study document."""
    document = Document(title=payload.title, content=payload.content)
    db.add(document)
    db.commit()
    db.refresh(document)  # Reload to pick up the generated id and timestamp.
    return document


@router.get("/", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    """Return all stored documents, newest first."""
    return db.query(Document).order_by(Document.created_at.desc()).all()


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """Return a single document by id, or 404 if it does not exist."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document