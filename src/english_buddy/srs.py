"""SM-2 spaced repetition, kept free of Flask/DB so it is easy to test."""

from dataclasses import dataclass
from enum import IntEnum

MIN_EASE = 1.3


class Grade(IntEnum):
    """The four answer buttons, mapped onto SM-2 quality (0-5)."""

    AGAIN = 1  # forgot
    HARD = 3
    GOOD = 4
    EASY = 5


@dataclass(frozen=True)
class SrsState:
    ease: float = 2.5
    interval_days: int = 0
    repetitions: int = 0

