"""FastAPI app: pages (server-rendered) + small JSON API + cron endpoint."""
import hmac
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy.orm import Session

from . import dictionary, emailer, learning
from .config import get_settings
from .db import get_session

HERE = Path(__file__).resolve().parent
app = FastAPI(title="PTE Vocab Daily")
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
templates = Jinja2Templates(directory=HERE / "templates")


def require_login(request: Request):
    """Single-user guard: APP_KEY via ?key= once (sets a cookie). No key configured = open (local dev)."""
    key = get_settings().app_key
    if not key:
        return
    given = request.query_params.get("key") or request.cookies.get("k") or ""
    if not hmac.compare_digest(given, key):
        raise HTTPException(401, "Thiếu hoặc sai khóa truy cập. Mở link trong email hằng ngày.")


def with_cookie(request: Request, response):
    key = request.query_params.get("key")
    if key:
        response.set_cookie("k", key, max_age=60 * 60 * 24 * 365, httponly=True, samesite="lax")
    return response


def ensure_words(s: Session):
    """Import the word list on first run (idempotent, cheap when already done)."""
    learning.import_words(s)


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/", response_class=HTMLResponse, dependencies=[Depends(require_login)])
def home(request: Request, s: Session = Depends(get_session)):
    ensure_words(s)
    user, today = learning.get_user(s), learning.local_today(get_settings().timezone)
    words = learning.todays_new_words(s, user, today)
    dictionary.enrich(s, words)
    ctx = {"stats": learning.stats(s, user, today), "words": words, "today": today,
           "queue_size": len(learning.study_queue(s, user, today))}
    return with_cookie(request, templates.TemplateResponse(request, "index.html", ctx))


@app.get("/study", response_class=HTMLResponse, dependencies=[Depends(require_login)])
def study(request: Request, s: Session = Depends(get_session)):
    ensure_words(s)
    user, today = learning.get_user(s), learning.local_today(get_settings().timezone)
    learning.todays_new_words(s, user, today)
    queue = learning.study_queue(s, user, today)
    dictionary.enrich(s, [w for _, w in queue[:30]])
    cards = [{"word_id": w.id, "headword": w.headword, "ipa": w.ipa, "audio_url": w.audio_url,
              "meanings": w.meanings, "synonyms": w.synonyms, "meaning_vi": w.meaning_vi,
              "is_new": uw.last_reviewed is None, "sublist": w.sublist} for uw, w in queue]
    return with_cookie(request, templates.TemplateResponse(request, "study.html", {"cards": cards}))


class Answer(BaseModel):
    word_id: int
    answer: str


@app.post("/api/review", dependencies=[Depends(require_login)])
def api_review(body: Answer, s: Session = Depends(get_session)):
    user, today = learning.get_user(s), learning.local_today(get_settings().timezone)
    try:
        uw = learning.record_answer(s, user, body.word_id, body.answer, today)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    except LookupError as e:
        raise HTTPException(404, str(e)) from e
    return {"word_id": uw.word_id, "due_on": uw.due_on.isoformat(), "interval": uw.interval}


@app.get("/settings", response_class=HTMLResponse, dependencies=[Depends(require_login)])
def settings_page(request: Request, s: Session = Depends(get_session)):
    return templates.TemplateResponse(request, "settings.html",
                                      {"user": learning.get_user(s), "min_limit": learning.MIN_REVIEW_LIMIT})


@app.post("/settings", dependencies=[Depends(require_login)])
def settings_save(review_limit: int = Form(...), s: Session = Depends(get_session)):
    learning.set_review_limit(s, learning.get_user(s), review_limit)
    return RedirectResponse("/settings?saved=1", status_code=303)


@app.get("/api/cron/daily")
def cron_daily(request: Request, s: Session = Depends(get_session)):
    """Called by Vercel Cron at 01:00 UTC = 08:00 Vietnam time."""
    cfg = get_settings()
    auth = request.headers.get("authorization", "")
    if not cfg.cron_secret or not hmac.compare_digest(auth, f"Bearer {cfg.cron_secret}"):
        raise HTTPException(401, "bad cron secret")
    ensure_words(s)
    user, today = learning.get_user(s), learning.local_today(cfg.timezone)
    words = learning.todays_new_words(s, user, today)
    dictionary.enrich(s, words)
    link = f"{cfg.base_url}/study" + (f"?key={cfg.app_key}" if cfg.app_key else "")
    subject, text, html = emailer.build_daily_email(words, link, today.strftime("%d/%m/%Y"))
    try:
        emailer.send_email(cfg, subject, text, html)
    except Exception as e:  # report, don't hide
        return JSONResponse({"sent": False, "error": str(e), "words": [w.headword for w in words]}, status_code=500)
    return {"sent": True, "words": [w.headword for w in words]}
