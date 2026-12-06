from datetime import date, timedelta

import pytest

from app.srs import CardState, review

D = date(2026, 12, 7)


def test_first_good_answer_due_tomorrow():
    st, due = review(CardState(), 4, D)
    assert (st.repetitions, st.interval, due) == (1, 1, D + timedelta(days=1))
    assert st.easiness == 2.5


def test_second_and_third_intervals():
    st, _ = review(CardState(), 4, D)
    st, due = review(st, 4, D)
    assert st.interval == 6 and due == D + timedelta(days=6)
    st, _ = review(st, 4, D)
    assert st.interval == 15  # round(6 * 2.5)


def test_fail_resets_repetitions_and_lowers_easiness():
    st = CardState(easiness=2.5, interval=15, repetitions=3)
    st, due = review(st, 1, D)
    assert (st.repetitions, st.interval) == (0, 1)
    assert st.easiness < 2.5


def test_easiness_never_below_1_3():
    st = CardState()
    for _ in range(10):
        st, _ = review(st, 0, D)
    assert st.easiness == 1.3


def test_easy_raises_easiness():
    st, _ = review(CardState(), 5, D)
    assert st.easiness == pytest.approx(2.6)


def test_rejects_bad_quality():
    with pytest.raises(ValueError):
        review(CardState(), 6, D)
