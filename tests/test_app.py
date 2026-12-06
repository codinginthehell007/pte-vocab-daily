from datetime import date

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/t.db")
    monkeypatch.setenv("APP_KEY", "secret")
    monkeypatch.setenv("CRON_SECRET", "cron")
    from app import db, dictionary, main
    db.get_engine.cache_clear()
    monkeypatch.setattr(dictionary, "enrich", lambda s, words, client=None: 0)  # no network in tests
    monkeypatch.setattr(main.learning, "local_today", lambda tz="": date(2026, 12, 7))
    yield TestClient(main.app)
    db.get_engine.cache_clear()


def test_requires_key(client):
    assert client.get("/").status_code == 401
    r = client.get("/?key=secret")
    assert r.status_code == 200 and "analyse" in r.text
    assert client.get("/study").status_code == 200  # cookie set by first visit


def test_review_flow(client):
    page = client.get("/study?key=secret")
    assert page.status_code == 200 and '"headword": "analyse"' in page.text
    r = client.post("/api/review", json={"word_id": 1, "answer": "good"})
    assert r.status_code == 200 and r.json()["due_on"] == "2026-12-08"
    assert client.post("/api/review", json={"word_id": 1, "answer": "bogus"}).status_code == 422
    assert client.post("/api/review", json={"word_id": 999, "answer": "good"}).status_code == 404


def test_settings_enforces_min(client):
    client.get("/?key=secret")
    client.post("/settings", data={"review_limit": "5"})
    assert 'value="10"' in client.get("/settings").text


def test_cron_auth_and_send(client, monkeypatch):
    from app import main
    assert client.get("/api/cron/daily").status_code == 401
    sent = {}
    monkeypatch.setattr(main.emailer, "send_email", lambda cfg, sub, text, html: sent.update(text=text))
    r = client.get("/api/cron/daily", headers={"Authorization": "Bearer cron"})
    assert r.status_code == 200 and r.json()["sent"] is True and len(r.json()["words"]) == 10
    assert "/study?key=secret" in sent["text"]


def test_cron_reports_unconfigured_email(client):
    r = client.get("/api/cron/daily", headers={"Authorization": "Bearer cron"})
    assert r.status_code == 500 and "SMTP_USER" in r.json()["error"]
