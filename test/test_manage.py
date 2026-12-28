import unicodedata
from datetime import timedelta

import pytest

from english_buddy import create_app
from english_buddy.models import Card, Deck, db, utcnow

# ---------- Fixtures ----------


@pytest.fixture
def app(database_uri):
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": database_uri})
    with app.app_context():
        deck = Deck(name="Test", description="")
        db.session.add_all(
            [
                deck,
                Card(deck=deck, word="apple", meaning="quả táo"),
                Card(deck=deck, word="book", meaning="quyển sách"),
            ]
        )
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _deck():
    return db.session.query(Deck).filter_by(name="Test").one()


def _card(word):
    return _deck().cards.filter_by(word=word).one()


# ---------- Decks ----------


def test_create_deck_redirects_to_its_page(client):
    resp = client.post("/decks/new", data={"name": "  IELTS   Writing ", "description": "x"})
    assert resp.status_code == 302
    deck = db.session.query(Deck).filter_by(name="IELTS Writing").one()
    assert resp.headers["Location"].endswith(f"/decks/{deck.id}")


def test_create_deck_requires_name(client):
    resp = client.post("/decks/new", data={"name": "  "})
    assert "Nhập tên bộ thẻ." in resp.get_data(as_text=True)
    assert db.session.query(Deck).count() == 1


def test_deck_name_must_be_unique_ignoring_case(client):
    resp = client.post("/decks/new", data={"name": "test"})
    assert "Đã có bộ thẻ trùng tên" in resp.get_data(as_text=True)
    assert db.session.query(Deck).count() == 1


@pytest.mark.parametrize("name", ["ĐỘNG VẬT", unicodedata.normalize("NFD", "Động vật")])
def test_deck_name_must_be_unique_for_vietnamese(client, name):
    client.post("/decks/new", data={"name": "Động vật"})
    resp = client.post("/decks/new", data={"name": name})
    assert "Đã có bộ thẻ trùng tên" in resp.get_data(as_text=True)
    assert db.session.query(Deck).count() == 2


def test_deck_names_with_different_accents_are_different(client):
    client.post("/decks/new", data={"name": "Động vật"})
    resp = client.post("/decks/new", data={"name": "Đồng vật"})
    assert resp.status_code == 302


def test_rename_deck_to_its_own_name_is_allowed(client):
    deck = _deck()
    resp = client.post(f"/decks/{deck.id}/edit", data={"name": "TEST", "description": "d"})
    assert resp.status_code == 302
    assert (deck.name, deck.description) == ("TEST", "d")


def test_rename_deck_rejects_name_of_another_deck(client):
    client.post("/decks/new", data={"name": "Động vật"})
    deck = _deck()
    resp = client.post(f"/decks/{deck.id}/edit", data={"name": "ĐỘNG VẬT"})
    assert "Đã có bộ thẻ trùng tên" in resp.get_data(as_text=True)
    db.session.refresh(deck)
    assert deck.name == "Test"


def test_delete_deck_removes_its_cards(client):
    deck_id = _deck().id
    assert client.get(f"/decks/{deck_id}/delete").status_code == 200  # confirmation page
    assert db.session.query(Deck).count() == 1  # GET must not delete
    resp = client.post(f"/decks/{deck_id}/delete")
    assert resp.status_code == 302
    assert db.session.query(Deck).count() == 0
    assert db.session.query(Card).count() == 0


# ---------- Cards ----------


def test_add_card(client):
    deck = _deck()
    resp = client.post(f"/decks/{deck.id}/cards", data={"word": " fish ", "meaning": "con cá"})
    assert resp.status_code == 302
    card = _card("fish")
    assert card.meaning == "con cá"
    assert card.due <= utcnow()  # new cards are due immediately


def test_add_card_rejects_duplicate_word_ignoring_case(client):
    deck = _deck()
    resp = client.post(f"/decks/{deck.id}/cards", data={"word": "Apple", "meaning": "táo"})
    assert resp.status_code == 422
    assert "đã có trong bộ thẻ này" in resp.get_data(as_text=True)
    assert deck.cards.count() == 2


@pytest.mark.parametrize("word", ["CAFÉ", unicodedata.normalize("NFD", "café")])
def test_add_card_rejects_duplicate_accented_word(client, word):
    deck = _deck()
    client.post(f"/decks/{deck.id}/cards", data={"word": "café", "meaning": "quán cà phê"})
    resp = client.post(f"/decks/{deck.id}/cards", data={"word": word, "meaning": "x"})
    assert resp.status_code == 422
    assert deck.cards.count() == 3


def test_add_card_keeps_typed_values_on_error(client):
    resp = client.post(f"/decks/{_deck().id}/cards", data={"word": "fish", "meaning": ""})
    html = resp.get_data(as_text=True)
    assert resp.status_code == 422
    assert "Nhập nghĩa của từ." in html
    assert 'value="fish"' in html


def test_same_word_allowed_in_another_deck(client):
    other = Deck(name="Other")
    db.session.add(other)
    db.session.commit()
    resp = client.post(f"/decks/{other.id}/cards", data={"word": "apple", "meaning": "táo"})
    assert resp.status_code == 302


def test_edit_card_keeps_review_progress(client):
    card = _card("apple")
    due = utcnow() + timedelta(days=6)
    card.repetitions, card.interval_days, card.due = 2, 6, due
    db.session.commit()

    resp = client.post(f"/cards/{card.id}/edit", data={"word": "apple", "meaning": "táo tây"})
    assert resp.status_code == 302
    db.session.refresh(card)
    assert card.meaning == "táo tây"
    assert (card.repetitions, card.interval_days, card.due) == (2, 6, due)


def test_edit_card_may_keep_its_own_word(client):
    resp = client.post(f"/cards/{_card('apple').id}/edit", data={"word": "Apple", "meaning": "táo"})
    assert resp.status_code == 302


def test_edit_card_rejects_word_of_another_card(client):
    card = _card("apple")
    resp = client.post(f"/cards/{card.id}/edit", data={"word": "Book", "meaning": "táo"})
    assert "đã có trong bộ thẻ này" in resp.get_data(as_text=True)
    db.session.refresh(card)
    assert card.word == "apple"


def test_reset_card(client):
    card = _card("apple")
    card.repetitions, card.interval_days, card.ease = 3, 15, 2.8
    card.due = utcnow() + timedelta(days=15)
    db.session.commit()

    client.post(f"/cards/{card.id}/reset")
    db.session.refresh(card)
    assert (card.repetitions, card.interval_days, card.ease) == (0, 0, 2.5)
    assert card.due <= utcnow()


def test_delete_card(client):
    card_id = _card("apple").id
    assert client.get(f"/cards/{card_id}/delete").status_code == 405  # POST only
    assert client.post(f"/cards/{card_id}/delete").status_code == 302
    assert [c.word for c in _deck().cards] == ["book"]


# ---------- Pages ----------


def test_management_pages_render(client):
    deck_id, card_id = _deck().id, _card("apple").id
    for url in [
        "/decks/new",
        f"/decks/{deck_id}",
        f"/decks/{deck_id}/edit",
        f"/cards/{card_id}/edit",
    ]:
        assert client.get(url).status_code == 200, url


@pytest.mark.parametrize(
    "url", ["/decks/9999", "/decks/9999/edit", "/decks/9999/delete", "/cards/9999/edit"]
)
def test_missing_deck_or_card_is_404(client, url):
    assert client.get(url).status_code == 404
