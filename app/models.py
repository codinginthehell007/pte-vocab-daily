"""Database models. Every learning row carries user_id so multi-user can be added later."""
from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), default="")
    name: Mapped[str] = mapped_column(String(100), default="")
    daily_new: Mapped[int] = mapped_column(Integer, default=10)
    review_limit: Mapped[int] = mapped_column(Integer, default=50)  # min 10, enforced in service


class Word(Base):
    __tablename__ = "words"
    id: Mapped[int] = mapped_column(primary_key=True)
    headword: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    sublist: Mapped[int] = mapped_column(Integer)
    rank: Mapped[int] = mapped_column(Integer)  # global learning order
    ipa: Mapped[str] = mapped_column(String(128), default="")
    audio_url: Mapped[str] = mapped_column(String(512), default="")
    meanings: Mapped[list] = mapped_column(JSON, default=list)   # [{pos, definition, example}]
    synonyms: Mapped[list] = mapped_column(JSON, default=list)
    meaning_vi: Mapped[str] = mapped_column(String(512), default="")
    enriched_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class UserWord(Base):
    """SM-2 state of one word for one user."""
    __tablename__ = "user_words"
    __table_args__ = (UniqueConstraint("user_id", "word_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id"))
    introduced_on: Mapped[date] = mapped_column(Date, index=True)
    easiness: Mapped[float] = mapped_column(Float, default=2.5)
    interval: Mapped[int] = mapped_column(Integer, default=0)
    repetitions: Mapped[int] = mapped_column(Integer, default=0)
    due_on: Mapped[date] = mapped_column(Date, index=True)
    last_reviewed: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ReviewLog(Base):
    """One answer. Source data for streak / retention (PDCA 'Check')."""
    __tablename__ = "review_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id"))
    quality: Mapped[int] = mapped_column(Integer)
    was_new: Mapped[bool] = mapped_column(default=False)
    mode: Mapped[str] = mapped_column(String(20), default="flashcard")
    reviewed_on: Mapped[date] = mapped_column(Date, index=True)
    reviewed_at: Mapped[datetime] = mapped_column(DateTime)
