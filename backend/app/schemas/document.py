"""
Pydantic schemas for the Document resource.

Schemas define the shape of request and response data. They are kept
separate from the database model so the API contract and the storage
layer can evolve independently.
"""

from datetime import datetime

from pydantic import BaseModel


class DocumentCreate(BaseModel):
    """Data the client must send to create a document."""

    title: str
    content: str


class DocumentResponse(BaseModel):
    """Data the API returns for a document."""

    id: int
    title: str
    content: str
    created_at: datetime

    # Allow building this schema directly from a SQLAlchemy model object.
    model_config = {"from_attributes": True}