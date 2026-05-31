"""
Summarization logic.

Turns study material into a summary of the requested length, with the
most important key terms highlighted using **bold** markdown.
"""

from app.core.config import OLLAMA_MODEL
from app.services.ai_client import client

# Maps a requested length to an instruction for the model.
LENGTH_GUIDANCE = {
    "short": "in 2 to 3 sentences",
    "medium": "in one concise paragraph",
    "long": "in several detailed paragraphs",
}


def summarize_text(content: str, length: str) -> str:
    """Summarize the given study material at the requested length."""
    guidance = LENGTH_GUIDANCE.get(length, LENGTH_GUIDANCE["medium"])

    system_prompt = (
        "You are a study assistant that writes clear, accurate summaries of "
        "study material for students. Summarize faithfully and never add "
        "information that is not present in the source text."
    )

    user_prompt = (
        f"Summarize the following study material {guidance}. "
        "Highlight the most important key terms by wrapping each one in double "
        "asterisks, for example **mitochondria**.\n\n"
        f"Study material:\n{content}"
    )

    # Call the local model. A low temperature keeps summaries focused.
    response = client.chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        options={"temperature": 0.3},
    )

    return response.message.content