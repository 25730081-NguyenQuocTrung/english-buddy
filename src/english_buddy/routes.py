from flask import Blueprint, abort, redirect, render_template, request, url_for  # noqa: F401

from . import srs
from .models import Card, Deck, db, utcnow  # noqa: F401
from .placeholder import todo

bp = Blueprint("main", __name__)


@bp.app_template_filter("humanize")
def humanize_filter(delta):
    return srs.humanize(delta)


@bp.get("/")
def index():
    now = utcnow()
    decks = [
        {
            "deck": d,
            "total": d.cards.count(),
            "due": d.due_count(now),
            "learned": d.cards.filter(Card.repetitions > 0).count(),
        }
        for d in Deck.query.order_by(Deck.name).all()
    ]
    total_due = sum(d["due"] for d in decks)
    first_due = next((d["deck"] for d in decks if d["due"]), None)
    return render_template("index.html", decks=decks, total_due=total_due, first_due=first_due)


# ---------- Flashcards ----------


@bp.get("/decks/<int:deck_id>/study")
def study(deck_id: int):
    return todo("Ôn flashcard", "07")


@bp.post("/cards/<int:card_id>/review")
def review(card_id: int):
    return todo("Ôn flashcard", "07")


# ---------- Quiz ----------


@bp.get("/decks/<int:deck_id>/quiz")
def quiz(deck_id: int):
    return todo("Quiz", "08")


@bp.post("/decks/<int:deck_id>/quiz")
def grade_quiz(deck_id: int):
    return todo("Quiz", "08")
