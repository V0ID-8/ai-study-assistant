"""
Entry point for the AI Study Assistant backend API.

Creates the FastAPI application, enables CORS for the frontend, builds the
database tables on startup, and registers the feature routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.models.document import Document  # noqa: F401  (registers the table with Base)
from app.models.flashcard import Deck, Flashcard  # noqa: F401  (registers the tables)
from app.models.quiz import Question, Quiz  # noqa: F401  (registers the tables)
from app.routers.documents import router as documents_router
from app.routers.flashcards import router as flashcards_router
from app.routers.quizzes import router as quizzes_router
from app.routers.summaries import router as summaries_router

# Create any tables that do not yet exist.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Study Assistant API",
    version="0.1.0",
)

# Allow the Vite dev server to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register the feature routers.
app.include_router(documents_router)
app.include_router(summaries_router)
app.include_router(quizzes_router)
app.include_router(flashcards_router)


@app.get("/")
def read_root():
    """Root endpoint. Confirms that the API is running."""
    return {"message": "AI Study Assistant API is running"}


@app.get("/health")
def health_check():
    """Health check endpoint, useful for monitoring and deployment."""
    return {"status": "ok"}