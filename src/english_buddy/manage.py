"""Creating, editing and deleting decks and cards."""

from flask import Blueprint

from .placeholder import todo

bp = Blueprint("manage", __name__)


@bp.route("/decks/new", methods=["GET", "POST"])
def new_deck():
    return todo("Tạo bộ thẻ", "06")


@bp.get("/decks/<int:deck_id>")
def deck(deck_id: int):
    return todo("Trang bộ thẻ", "06")


@bp.route("/decks/<int:deck_id>/edit", methods=["GET", "POST"])
def edit_deck(deck_id: int):
    return todo("Sửa bộ thẻ", "06")


@bp.route("/decks/<int:deck_id>/delete", methods=["GET", "POST"])
def delete_deck(deck_id: int):
    return todo("Xoá bộ thẻ", "06")


@bp.post("/decks/<int:deck_id>/cards")
def add_card(deck_id: int):
    return todo("Thêm thẻ", "06")


@bp.route("/cards/<int:card_id>/edit", methods=["GET", "POST"])
def edit_card(card_id: int):
    return todo("Sửa thẻ", "06")


@bp.post("/cards/<int:card_id>/reset")
def reset_card(card_id: int):
    return todo("Học lại thẻ", "06")


@bp.post("/cards/<int:card_id>/delete")
def delete_card(card_id: int):
    return todo("Xoá thẻ", "06")
