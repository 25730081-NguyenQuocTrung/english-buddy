import pytest
from flask import Flask
from sqlalchemy.exc import IntegrityError

from english_buddy.models import Card, Deck, db, utcnow


@pytest.fixture
def app(database_uri):
    """Create an isolated Flask app for testing."""
    app = Flask(__name__)

    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=database_uri,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    db.init_app(app)

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def deck(app):
    """Create a sample vocabulary deck."""
    deck = Deck(name="Fruits", description="Fruit vocabulary")

    db.session.add(deck)
    db.session.commit()

    return deck


@pytest.fixture
def card(deck):
    """Create a sample vocabulary card."""
    card = Card(
        deck=deck,
        word="Apple",
        meaning="Quả táo",
    )

    db.session.add(card)
    db.session.commit()

    return card


# TC01
def test_create_card(card):
    assert card.word == "Apple"
    assert card.meaning == "Quả táo"


# TC02
def test_card_auto_id(card):
    assert card.id is not None
    assert isinstance(card.id, int)


# TC03
def test_card_requires_deck(app):
    card = Card(
        word="Apple",
        meaning="Quả táo",
    )

    db.session.add(card)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


# TC04
def test_card_requires_word(deck):
    card = Card(
        deck=deck,
        meaning="Quả táo",
    )

    db.session.add(card)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


# TC05
def test_card_requires_meaning(deck):
    card = Card(
        deck=deck,
        word="Apple",
    )

    db.session.add(card)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


# TC06
def test_default_phonetic(card):
    assert card.phonetic == ""


# TC07
def test_default_example(card):
    assert card.example == ""


# TC08
def test_default_ease(card):
    assert card.ease == pytest.approx(2.5)


# TC09
def test_default_interval_days(card):
    assert card.interval_days == 0


# TC10
def test_default_repetitions(card):
    assert card.repetitions == 0


# TC11
def test_default_due(deck):
    before = utcnow()

    card = Card(
        deck=deck,
        word="Orange",
        meaning="Quả cam",
    )

    db.session.add(card)
    db.session.commit()

    after = utcnow()

    assert before <= card.due <= after
    assert card.due.tzinfo is None


# TC12
def test_card_deck_relationship(card, deck):
    assert card.deck == deck
    assert card.deck_id == deck.id
    assert card.deck.name == "Fruits"


# TC13
def test_deck_multiple_cards(card, deck):
    second_card = Card(
        deck=deck,
        word="Banana",
        meaning="Quả chuối",
    )

    db.session.add(second_card)
    db.session.commit()

    assert deck.cards.count() == 2


# TC14
def test_same_word_in_different_decks(card):
    another_deck = Deck(name="Basic English")

    another_card = Card(
        deck=another_deck,
        word="Apple",
        meaning="Quả táo",
    )

    db.session.add(another_deck)
    db.session.add(another_card)
    db.session.commit()

    assert card.word == another_card.word
    assert card.deck_id != another_card.deck_id


# TC15
def test_delete_deck_cascades_cards(card, deck):
    card_id = card.id

    db.session.delete(deck)
    db.session.commit()

    assert db.session.get(Card, card_id) is None