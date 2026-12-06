"""Learning service: daily batch of new words, study queue, answers, stats."""
import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import srs
from .models import ReviewLog, User, UserWord, Word

MIN_REVIEW_LIMIT = 10
# Do not pile up more than this many never-studied words (in batches of daily_new).
MAX_UNSEEN_BATCHES = 3
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "awl_sublists.json"


def local_today(tz: str = "Asia/Ho_Chi_Minh") -> date:
    return datetime.now(ZoneInfo(tz)).date()


def import_words(s: Session, path: Path = DATA_FILE) -> int:
    """Insert missing words in learning order (sublist, then list order). Idempotent."""
    data = json.loads(path.read_text(encoding="utf-8"))
    existing = set(s.scalars(select(Word.headword)))
    rank, added = 0, 0
    for sub in sorted(data["sublists"], key=int):
        for hw in data["sublists"][sub]:
            rank += 1
            if hw not in existing:
                s.add(Word(headword=hw, sublist=int(sub), rank=rank))
                added += 1
    s.commit()
    return added


def get_user(s: Session, user_id: int = 1) -> User:
    user = s.get(User, user_id)
    if user is None:
        user = User(id=user_id)
        s.add(user)
        s.commit()
    return user


def set_review_limit(s: Session, user: User, limit: int) -> int:
    user.review_limit = max(MIN_REVIEW_LIMIT, int(limit))
    s.commit()
    return user.review_limit


def todays_new_words(s: Session, user: User, today: date) -> list[Word]:
    """Words introduced today; picks the next batch on the first call of the day."""
    rows = s.execute(
        select(Word).join(UserWord, UserWord.word_id == Word.id)
        .where(UserWord.user_id == user.id, UserWord.introduced_on == today)
        .order_by(Word.rank)
    ).scalars().all()
    if rows:
        return list(rows)
    unseen = s.scalar(
        select(func.count()).select_from(UserWord)
        .where(UserWord.user_id == user.id, UserWord.last_reviewed.is_(None))
    )
    if unseen >= MAX_UNSEEN_BATCHES * user.daily_new:
        return []
    known = select(UserWord.word_id).where(UserWord.user_id == user.id)
    batch = s.scalars(
        select(Word).where(Word.id.not_in(known)).order_by(Word.rank).limit(user.daily_new)
    ).all()
    for w in batch:
        s.add(UserWord(user_id=user.id, word_id=w.id, introduced_on=today, due_on=today))
    s.commit()
    return list(batch)


def study_queue(s: Session, user: User, today: date) -> list[tuple[UserWord, Word]]:
    """Due reviews (capped by review_limit) followed by introduced-but-unstudied words."""
    base = select(UserWord, Word).join(Word, Word.id == UserWord.word_id).where(UserWord.user_id == user.id)
    reviews = s.execute(
        base.where(UserWord.last_reviewed.is_not(None), UserWord.due_on <= today)
        .order_by(UserWord.due_on, Word.rank).limit(max(MIN_REVIEW_LIMIT, user.review_limit))
    ).all()
    new = s.execute(base.where(UserWord.last_reviewed.is_(None)).order_by(UserWord.introduced_on, Word.rank)).all()
    return [tuple(r) for r in reviews] + [tuple(r) for r in new]


def record_answer(s: Session, user: User, word_id: int, button: str, today: date,
                  now: datetime | None = None, mode: str = "flashcard") -> UserWord:
    if button not in srs.BUTTONS:
        raise ValueError(f"unknown answer '{button}', expected one of {list(srs.BUTTONS)}")
    uw = s.scalar(select(UserWord).where(UserWord.user_id == user.id, UserWord.word_id == word_id))
    if uw is None:
        raise LookupError(f"word {word_id} has not been introduced to user {user.id}")
    quality = srs.BUTTONS[button]
    was_new = uw.last_reviewed is None
    state, due = srs.review(srs.CardState(uw.easiness, uw.interval, uw.repetitions), quality, today)
    uw.easiness, uw.interval, uw.repetitions, uw.due_on = state.easiness, state.interval, state.repetitions, due
    uw.last_reviewed = now or datetime.now(UTC).replace(tzinfo=None)
    s.add(ReviewLog(user_id=user.id, word_id=word_id, quality=quality, was_new=was_new, mode=mode,
                    reviewed_on=today, reviewed_at=uw.last_reviewed))
    s.commit()
    return uw


def stats(s: Session, user: User, today: date) -> dict:
    learned = s.scalar(select(func.count()).select_from(UserWord)
                       .where(UserWord.user_id == user.id, UserWord.last_reviewed.is_not(None)))
    total = s.scalar(select(func.count()).select_from(Word))
    days = set(s.scalars(select(ReviewLog.reviewed_on).where(ReviewLog.user_id == user.id).distinct()))
    streak, d = 0, today if today in days else today - timedelta(days=1)
    while d in days:
        streak, d = streak + 1, d - timedelta(days=1)
    since = today - timedelta(days=30)
    recall = s.execute(select(ReviewLog.quality).where(
        ReviewLog.user_id == user.id, ReviewLog.was_new.is_(False), ReviewLog.reviewed_on >= since)).scalars().all()
    retention = round(100 * sum(q >= 3 for q in recall) / len(recall)) if recall else None
    due = s.scalar(select(func.count()).select_from(UserWord).where(
        UserWord.user_id == user.id, UserWord.last_reviewed.is_not(None), UserWord.due_on <= today))
    reviewed_today = s.scalar(select(func.count()).select_from(ReviewLog).where(
        ReviewLog.user_id == user.id, ReviewLog.reviewed_on == today))
    return {"learned": learned, "total": total, "streak": streak, "retention_30d": retention,
            "due_today": due, "reviewed_today": reviewed_today}
