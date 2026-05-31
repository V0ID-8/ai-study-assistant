"""
Database configuration for the AI Study Assistant.

Sets up the SQLAlchemy engine, a session factory, the declarative base
class that all models inherit from, and a dependency that provides a
database session to API routes.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# The database is a single SQLite file inside the backend folder.
# "check_same_thread": False is required so SQLite can be used across
# FastAPI's worker threads.
DATABASE_URL = "sqlite:///./study_assistant.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# Calling SessionLocal() creates a new database session.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Every model class inherits from this Base.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that provides a database session to a route and
    guarantees it is closed afterward, even if an error occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()