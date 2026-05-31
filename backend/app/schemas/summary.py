"""
Pydantic schemas for the summarize feature.
"""

from enum import Enum

from pydantic import BaseModel


class SummaryLength(str, Enum):
    """Allowed summary lengths. Using an enum validates the input and
    produces a dropdown in the interactive API docs."""

    short = "short"
    medium = "medium"
    long = "long"


class SummaryResponse(BaseModel):
    """The summary returned to the client."""

    document_id: int
    length: SummaryLength
    summary: str