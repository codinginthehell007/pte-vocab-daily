"""SM-2 (SuperMemo 2) scheduling. Pure functions, no DB."""
from dataclasses import dataclass
from datetime import date, timedelta

# UI buttons -> SM-2 quality (0-5)
BUTTONS = {"again": 1, "hard": 3, "good": 4, "easy": 5}


@dataclass
class CardState:
    easiness: float = 2.5
    interval: int = 0
    repetitions: int = 0


def review(state: CardState, quality: int, today: date) -> tuple[CardState, date]:
    """Return the new state and the next due date for an answer of `quality` (0-5)."""
    if not 0 <= quality <= 5:
        raise ValueError(f"quality must be 0..5, got {quality}")
    ef = state.easiness + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ef = max(1.3, round(ef, 4))
    if quality < 3:
        reps, interval = 0, 1
    else:
        reps = state.repetitions + 1
        if reps == 1:
            interval = 1
        elif reps == 2:
            interval = 6
        else:
            interval = round(state.interval * ef)
    new = CardState(easiness=ef, interval=interval, repetitions=reps)
    return new, today + timedelta(days=interval)
