"""
Flashcard generation logic.

Prompts the local model for question/answer cards in strict JSON, validates
the result, and retries if the output is malformed.
"""

import json

from pydantic import ValidationError

from app.core.config import OLLAMA_MODEL
from app.schemas.flashcard import GeneratedDeck
from app.services.ai_client import client


def generate_flashcards(content: str, num_cards: int, max_attempts: int = 3) -> GeneratedDeck:
    """Generate and validate flashcards from the given study material."""
    system_prompt = (
        "You are a study assistant that creates flashcards from study "
        "material. Each card has a short 'front' (a question or term) and a "
        "concise 'back' (the answer or definition). You always respond with "
        "valid JSON only."
    )

    user_prompt = (
        f"Create {num_cards} flashcards from the study material below. "
        "Each card should test one important concept.\n\n"
        "Respond with a JSON object in exactly this shape:\n"
        "{\n"
        '  "cards": [\n'
        '    {"front": "question or term", "back": "answer or definition"}\n'
        "  ]\n"
        "}\n\n"
        "Base every card only on the study material. Do not invent facts.\n\n"
        f"Study material:\n{content}"
    )

    last_error = None
    for _ in range(max_attempts):
        response = client.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            format="json",
            options={"temperature": 0.4},
        )
        raw = response["message"]["content"]
        try:
            data = json.loads(raw)
            return GeneratedDeck(**data)
        except (json.JSONDecodeError, ValidationError, TypeError) as exc:
            last_error = exc

    raise ValueError(
        f"The model did not return valid flashcard data after {max_attempts} attempts. "
        f"Last error: {last_error}"
    )
