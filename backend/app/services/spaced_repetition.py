"""
Spaced-repetition scheduling using a simplified SM-2 algorithm.

Given a card's current state and how well it was recalled (quality 0-5),
this returns the updated ease factor, interval, repetition count, and the
next due date.
"""

from datetime import datetime, timedelta, timezone

MIN_EASE_FACTOR = 1.3


def schedule_review(ease_factor: float, interval: int, repetitions: int, quality: int):
    """Apply SM-2 and return (ease_factor, interval, repetitions, due_date)."""
    if quality < 3:
        # Recall failed: reset progress and show the card again immediately.
        repetitions = 0
        interval = 0
    else:
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = round(interval * ease_factor)
        repetitions += 1

    # Update the ease factor using the SM-2 formula, clamped to a minimum.
    ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ease_factor = max(MIN_EASE_FACTOR, ease_factor)

    due_date = datetime.now(timezone.utc) + timedelta(days=interval)
    return ease_factor, interval, repetitions, due_date