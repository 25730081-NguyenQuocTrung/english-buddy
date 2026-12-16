from english_buddy.models import Card


def test_table_name():
    assert Card.__tablename__ == "card"


def test_card_columns():
    expected = {
        "id",
        "deck_id",
        "word",
        "meaning",
        "phonetic",
        "example",
        "ease",
        "interval_days",
        "repetitions",
        "due",
    }

    assert set(Card.__table__.columns.keys()) == expected


def test_primary_key():
    assert Card.__table__.c.id.primary_key


def test_foreign_key():
    foreign_keys = Card.__table__.c.deck_id.foreign_keys

    assert any(
        fk.target_fullname == "deck.id"
        for fk in foreign_keys
    )


def test_required_columns():
    required = [
        "deck_id",
        "word",
        "meaning",
        "ease",
        "interval_days",
        "repetitions",
        "due",
    ]

    for name in required:
        assert not Card.__table__.c[name].nullable


def test_indexes():
    assert Card.__table__.c.deck_id.index
    assert Card.__table__.c.due.index


def test_default_values():
    columns = Card.__table__.c

    assert columns.phonetic.default.arg == ""
    assert columns.example.default.arg == ""
    assert columns.ease.default.arg == 2.5
    assert columns.interval_days.default.arg == 0
    assert columns.repetitions.default.arg == 0
    assert callable(columns.due.default.arg)


def test_word_not_unique():
    assert not Card.__table__.c.word.unique