"""
Answer grading logic.

Multiple choice and true/false answers are graded by a direct comparison.
Short answers are judged by the local model (allowing for different
wording), with a simple text-match fallback if the model is unavailable
or returns something unexpected, so scoring never crashes.
"""

import json

from app.core.config import OLLAMA_MODEL
from app.services.ai_client import client


def _grade_short_answer(prompt: str, expected: str, student_answer: str) -> bool:
    """Use the model to decide whether a short answer is essentially correct."""
    system_prompt = (
        "You grade short quiz answers. Allow different wording as long as the "
        "meaning is correct. You always respond with valid JSON only."
    )
    user_prompt = (
        f"Question: {prompt}\n"
        f"Expected answer: {expected}\n"
        f"Student answer: {student_answer}\n\n"
        'Respond with {"correct": true} or {"correct": false}.'
    )

    try:
        response = client.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            format="json",
            options={"temperature": 0},
        )
        data = json.loads(response["message"]["content"])
        return bool(data.get("correct", False))
    except Exception:
        # Fallback: accept if either answer contains the other.
        expected_norm = expected.strip().lower()
        student_norm = student_answer.strip().lower()
        return expected_norm in student_norm or student_norm in expected_norm


def grade_answer(question_type: str, prompt: str, correct_answer: str, student_answer: str) -> bool:
    """Return True if the student's answer is correct for this question type."""
    student = (student_answer or "").strip()
    if not student:
        return False  # no answer given

    if question_type in ("mcq", "true_false"):
        return student.lower() == correct_answer.strip().lower()

    # short_answer
    return _grade_short_answer(prompt, correct_answer, student)