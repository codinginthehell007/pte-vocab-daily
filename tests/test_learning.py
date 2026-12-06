import json
from datetime import date, timedelta

import pytest

from app import learning
from app.models import Word

D = date(2026, 12, 7)


def test_import_is_idempotent_and_ordered(session):
    added = learning.import_words(session)
    assert added == 180
    assert learning.import_words(session) == 0
    first = session.query(Word).order_by(Word.rank).first()
    assert (first.headword, first.sublist) == ("analyse", 1)


def test_word_list_has_no_duplicates():
    data = json.loads(learning.DATA_FILE.read_text())
    words = [w for ws in data["sublists"].values() for w in ws]
    assert len(words) == len(set(words))


def test_ten_new_words_per_day_stable_within_day(session):
    learning.import_words(session)
    user = learning.get_user(session)
    day1 = learning.todays_new_words(session, user, D)
    assert len(day1) == 10
    assert [w.headword for w in day1] == [w.headword for w in learning.todays_new_words(session, user, D)]
    day2 = learning.todays_new_words(session, user, D + timedelta(days=1))
    assert not {w.id for w in day1} & {w.id for w in day2}
    assert day2[0].headword == "constitute"  # 11th AWL sublist-1 word


def test_new_words_pause_when_backlog_is_large(session):
    learning.import_words(session)
    user = learning.get_user(session)
    for k in range(3):
        assert len(learning.todays_new_words(session, user, D + timedelta(days=k))) == 10
    assert learning.todays_new_words(session, user, D + timedelta(days=3)) == []


def test_answer_schedules_and_queue(session):
    learning.import_words(session)
    user = learning.get_user(session)
    words = learning.todays_new_words(session, user, D)
    assert len(learning.study_queue(session, user, D)) == 10
    learning.record_answer(session, user, words[0].id, "good", D)
    learning.record_answer(session, user, words[1].id, "again", D)
    q = learning.study_queue(session, user, D)
    assert len(q) == 8  # 8 still new; reviewed ones are due tomorrow
    tomorrow = learning.study_queue(session, user, D + timedelta(days=1))
    assert {w.headword for _, w in tomorrow[:2]} == {words[0].headword, words[1].headword}


def test_review_limit_minimum_10(session):
    user = learning.get_user(session)
    assert learning.set_review_limit(session, user, 3) == 10
    assert learning.set_review_limit(session, user, 25) == 25


def test_record_answer_errors(session):
    learning.import_words(session)
    user = learning.get_user(session)
    w = learning.todays_new_words(session, user, D)[0]
    with pytest.raises(ValueError):
        learning.record_answer(session, user, w.id, "maybe", D)
    with pytest.raises(LookupError):
        learning.record_answer(session, user, 9999, "good", D)


def test_stats_streak_and_retention(session):
    learning.import_words(session)
    user = learning.get_user(session)
    words = learning.todays_new_words(session, user, D)
    for w in words[:4]:
        learning.record_answer(session, user, w.id, "good", D)
    d2 = D + timedelta(days=1)
    learning.record_answer(session, user, words[0].id, "good", d2)
    learning.record_answer(session, user, words[1].id, "again", d2)
    st = learning.stats(session, user, d2)
    assert st["learned"] == 4 and st["streak"] == 2 and st["retention_30d"] == 50
    assert learning.stats(session, user, d2 + timedelta(days=2))["streak"] == 0
