"""
Shared Ollama client.

Builds one client pointed at the local Ollama server so every feature
(summaries, quizzes, flashcards) reuses the same connection. The model
runs entirely on this machine: no API key and no internet required.
"""

from ollama import Client

from app.core.config import OLLAMA_HOST

client = Client(host=OLLAMA_HOST)