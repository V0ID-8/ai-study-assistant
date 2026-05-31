"""
Quiz generation logic.

Prompts the local model for quiz questions in strict JSON, then validates
the result. Because small local models occasionally return malformed JSON,
generation is retried a few times before giving up.
"""

import json

from pydantic import ValidationError

from app.core.config import OLLAMA_MODEL
from app.schemas.quiz import GeneratedQuiz
from app.services.ai_client import client

# Instruction added to the prompt depending on the requested question type.
TYPE_INSTRUCTIONS = {
    "mcq": 'Every question must be multiple choice (type "mcq").',
    "true_false": 'Every question must be true or false (type "true_false").',
    "short_answer": 'Every question must be short answer (type "short_answer").',
    "mixed": "Use a mix of multiple choice, true/false, and short answer questions.",
}


def generate_quiz(content: str, num_questions: int, question_type: str, max_attempts: int = 3) -> GeneratedQuiz:
    """Generate and validate a quiz from the given study material."""
    type_instruction = TYPE_INSTRUCTIONS.get(question_type, TYPE_INSTRUCTIONS["mixed"])

    system_prompt = (
        "You are a study assistant that writes accurate quiz questions based "
        "only on the study material you are given. You always respond with "
        "valid JSON and nothing else."
    )

    user_prompt = (
        f"Create {num_questions} quiz questions from the study material below. "
        f"{type_instruction}\n\n"
        "Respond with a JSON object in exactly this shape:\n"
        "{\n"
        '  "questions": [\n'
        "    {\n"
        '      "type": "mcq",\n'
        '      "prompt": "the question text",\n'
        '      "options": ["option 1", "option 2", "option 3", "option 4"],\n'
        '      "correct_answer": "the correct option text",\n'
        '      "explanation": "why the answer is correct"\n'
        "    }\n"
        "  ]\n"
        "}\n\n"
        "Rules:\n"
        '- For "mcq": give exactly 4 options; "correct_answer" must exactly match one option.\n'
        '- For "true_false": "options" must be ["True", "False"]; "correct_answer" is "True" or "False".\n'
        '- For "short_answer": set "options" to null; "correct_answer" is a few words.\n'
        "- Base every question only on the study material. Do not invent facts.\n\n"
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
            format="json",  # asks Ollama to constrain the output to valid JSON
            options={"temperature": 0.4},
        )
        raw = response["message"]["content"]
        try:
            data = json.loads(raw)
            return GeneratedQuiz(**data)  # raises if the shape is wrong
        except (json.JSONDecodeError, ValidationError, TypeError) as exc:
            last_error = exc  # try again

    raise ValueError(
        f"The model did not return valid quiz data after {max_attempts} attempts. "
        f"Last error: {last_error}"
    )