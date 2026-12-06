"""Settings read from environment variables. See .env.example."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str
    app_key: str          # secret in the daily link; empty = no login (local dev)
    cron_secret: str      # Vercel Cron sends "Authorization: Bearer <CRON_SECRET>"
    base_url: str
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    mail_to: str
    timezone: str


def get_settings() -> Settings:
    db = os.getenv("DATABASE_URL", "sqlite:///./local.db")
    # Neon/Heroku style URLs -> SQLAlchemy psycopg3 driver
    if db.startswith("postgres://"):
        db = "postgresql+psycopg://" + db[len("postgres://"):]
    elif db.startswith("postgresql://"):
        db = "postgresql+psycopg://" + db[len("postgresql://"):]
    return Settings(
        database_url=db,
        app_key=os.getenv("APP_KEY", ""),
        cron_secret=os.getenv("CRON_SECRET", ""),
        base_url=os.getenv("BASE_URL", "http://localhost:8000").rstrip("/"),
        smtp_host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
        smtp_port=int(os.getenv("SMTP_PORT", "465")),
        smtp_user=os.getenv("SMTP_USER", ""),
        smtp_password=os.getenv("SMTP_PASSWORD", ""),
        mail_to=os.getenv("MAIL_TO", ""),
        timezone=os.getenv("APP_TZ", "Asia/Ho_Chi_Minh"),
    )
