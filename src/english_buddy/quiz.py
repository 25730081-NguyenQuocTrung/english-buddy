import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    card_id: int
    word: str
    options: list[str]
    answer: str


def build_quiz(
    cards: list[tuple[int, str, str]],
    num_questions: int = 10,
    num_options: int = 4,
    rng: random.Random | None = None,
) -> list[Question]:
    rng = rng or random.Random()
    unique = set()
    for _, _, meaning in cards:
        unique.add(meaning)
    meanings = list(unique)
    picked = rng.sample(cards, k=min(num_questions, len(cards)))

    questions = []
    for card_id, word, meaning in picked:
        others = []
        for m in meanings:
            if m != meaning:
                others.append(m)
        distractors = rng.sample(others, k=min(num_options - 1, len(others)))
        options = [meaning, *distractors]
        rng.shuffle(options)
        questions.append(
            Question(card_id=card_id, word=word, options=options, answer=meaning)
        )
    return questions
