from datetime import timedelta

import pytest

from english_buddy import create_app, srs
from english_buddy.models import Card, Deck, db, utcnow

# ---------- Fixtures ----------


@pytest.fixture
def app(database_uri):
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": database_uri,
        }
    )

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_deck(app):
    with app.app_context():
        now = utcnow()

        deck = Deck(
            name="Test Vocabulary",
            description="Flashcard testing",
        )

        db.session.add(deck)
        db.session.flush()

        card1 = Card(
            deck_id=deck.id,
            word="Apple",
            meaning="Quả táo",
            phonetic="/ˈæp.əl/",
            example="I eat an apple.",
            due=now - timedelta(days=2),
        )

        card2 = Card(
            deck_id=deck.id,
            word="Book",
            meaning="Quyển sách",
            due=now - timedelta(days=1),
        )

        card3 = Card(
            deck_id=deck.id,
            word="Computer",
            meaning="Máy tính",
            due=now + timedelta(days=2),
        )

        db.session.add_all([card1, card2, card3])
        db.session.commit()

        return {
            "deck_id": deck.id,
            "card1_id": card1.id,
            "card2_id": card2.id,
            "card3_id": card3.id,
        }


# ---------- Study Route Tests ----------


def test_study_page(client, sample_deck):
    deck_id = sample_deck["deck_id"]

    response = client.get(f"/decks/{deck_id}/study")

    assert response.status_code == 200
    assert "Apple" in response.get_data(as_text=True)


def test_study_deck_not_found(client):
    response = client.get("/decks/999999/study")

    assert response.status_code == 404


def test_study_selects_earliest_due_card(client, sample_deck):
    deck_id = sample_deck["deck_id"]

    response = client.get(f"/decks/{deck_id}/study")
    html = response.get_data(as_text=True)

    assert "Apple" in html
    assert "Book" not in html


def test_study_excludes_future_card(client, sample_deck):
    deck_id = sample_deck["deck_id"]

    response = client.get(f"/decks/{deck_id}/study")
    html = response.get_data(as_text=True)

    assert "Computer" not in html


def test_study_remaining_count(client, sample_deck):
    deck_id = sample_deck["deck_id"]

    response = client.get(f"/decks/{deck_id}/study")

    assert "Còn 2 thẻ" in response.get_data(as_text=True)


def test_study_grade_buttons(client, sample_deck):
    deck_id = sample_deck["deck_id"]

    response = client.get(f"/decks/{deck_id}/study")
    html = response.get_data(as_text=True)

    assert "Quên" in html
    assert "Khó" in html
    assert "Nhớ" in html
    assert "Dễ" in html


def test_study_preview_intervals(client, sample_deck):
    deck_id = sample_deck["deck_id"]

    response = client.get(f"/decks/{deck_id}/study")
    html = response.get_data(as_text=True)

    assert "10 phút" in html
    assert "1 ngày" in html


def test_study_preview_does_not_change_card(
    app, client, sample_deck
):
    card_id = sample_deck["card1_id"]
    deck_id = sample_deck["deck_id"]

    with app.app_context():
        card = db.session.get(Card, card_id)

        before = (
            card.ease,
            card.interval_days,
            card.repetitions,
            card.due,
        )

    client.get(f"/decks/{deck_id}/study")

    with app.app_context():
        card = db.session.get(Card, card_id)

        after = (
            card.ease,
            card.interval_days,
            card.repetitions,
            card.due,
        )

    assert before == after


# ---------- Review Route Tests ----------


@pytest.mark.parametrize(
    "grade, expected_ease, expected_interval, expected_repetitions",
    [
        (srs.Grade.AGAIN, 2.30, 0, 0),
        (srs.Grade.HARD, 2.36, 1, 1),
        (srs.Grade.GOOD, 2.50, 1, 1),
        (srs.Grade.EASY, 2.60, 1, 1),
    ],
)
def test_review_valid_grades(
    app,
    client,
    sample_deck,
    grade,
    expected_ease,
    expected_interval,
    expected_repetitions,
):
    card_id = sample_deck["card1_id"]
    deck_id = sample_deck["deck_id"]

    before = utcnow()

    response = client.post(
        f"/cards/{card_id}/review",
        data={"grade": grade.value},
    )

    after = utcnow()

    assert response.status_code == 302
    assert response.headers["Location"].endswith(
        f"/decks/{deck_id}/study"
    )

    with app.app_context():
        card = db.session.get(Card, card_id)

        assert card.ease == pytest.approx(expected_ease)
        assert card.interval_days == expected_interval
        assert card.repetitions == expected_repetitions

        delay = (
            timedelta(minutes=10)
            if grade == srs.Grade.AGAIN
            else timedelta(days=1)
        )

        assert before + delay <= card.due <= after + delay

        assert card.word == "Apple"
        assert card.meaning == "Quả táo"


@pytest.mark.parametrize("grade", ["99", "abc", "2", "0", ""])
def test_review_invalid_grade(client, sample_deck, grade):
    card_id = sample_deck["card1_id"]

    response = client.post(
        f"/cards/{card_id}/review",
        data={"grade": grade},
    )

    assert response.status_code == 400


def test_review_missing_grade(client, sample_deck):
    card_id = sample_deck["card1_id"]

    response = client.post(
        f"/cards/{card_id}/review",
        data={},
    )

    assert response.status_code == 400


def test_review_card_not_found(client):
    response = client.post(
        "/cards/999999/review",
        data={"grade": 4},
    )

    assert response.status_code == 404


def test_review_invalid_grade_does_not_change_card(
    app, client, sample_deck
):
    card_id = sample_deck["card1_id"]

    with app.app_context():
        card = db.session.get(Card, card_id)

        before = (
            card.ease,
            card.interval_days,
            card.repetitions,
            card.due,
        )

    response = client.post(
        f"/cards/{card_id}/review",
        data={"grade": 99},
    )

    assert response.status_code == 400

    with app.app_context():
        card = db.session.get(Card, card_id)

        after = (
            card.ease,
            card.interval_days,
            card.repetitions,
            card.due,
        )

    assert before == after


def test_review_moves_to_next_card(client, sample_deck):
    card_id = sample_deck["card1_id"]

    response = client.post(
        f"/cards/{card_id}/review",
        data={"grade": 4},
        follow_redirects=True,
    )

    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Book" in html
    assert "Còn 1 thẻ" in html


# ---------- Completion Tests ----------


def test_study_empty_deck(app, client):
    with app.app_context():
        deck = Deck(name="Empty Deck")

        db.session.add(deck)
        db.session.commit()

        deck_id = deck.id

    response = client.get(f"/decks/{deck_id}/study")

    assert response.status_code == 200
    assert "Bộ thẻ còn trống" in response.get_data(as_text=True)


def test_study_no_due_cards(app, client):
    with app.app_context():
        deck = Deck(name="Future Deck")

        db.session.add(deck)
        db.session.flush()

        card = Card(
            deck_id=deck.id,
            word="Future",
            meaning="Tương lai",
            due=utcnow() + timedelta(days=2),
        )

        db.session.add(card)
        db.session.commit()

        deck_id = deck.id

    response = client.get(f"/decks/{deck_id}/study")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Đã ôn hết thẻ đến hạn" in html
    assert "2 ngày" in html


def test_study_complete_session(client, sample_deck):
    card1_id = sample_deck["card1_id"]
    card2_id = sample_deck["card2_id"]

    client.post(
        f"/cards/{card1_id}/review",
        data={"grade": 4},
    )

    response = client.post(
        f"/cards/{card2_id}/review",
        data={"grade": 4},
        follow_redirects=True,
    )

    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Đã ôn hết thẻ đến hạn" in html
    assert "1 ngày" in html