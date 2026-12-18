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
    return todo("Trang chủ", "05")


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
