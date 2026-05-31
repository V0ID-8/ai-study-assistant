"""
Entry point for the AI Study Assistant backend API.

This module creates the FastAPI application instance and defines the
initial routes. As the project grows, feature-specific routes will move
into the routers/ package and be included from here.
"""

from fastapi import FastAPI

# Create the FastAPI application instance.
# The title and version appear in the auto-generated docs at /docs.
app = FastAPI(
    title="AI Study Assistant API",
    version="0.1.0",
)


@app.get("/")
def read_root():
    """Root endpoint. Confirms that the API is running."""
    return {"message": "AI Study Assistant API is running"}


@app.get("/health")
def health_check():
    """Health check endpoint, useful for monitoring and deployment."""
    return {"status": "ok"}