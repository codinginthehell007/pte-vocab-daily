# PTE Vocab Daily
Desktop web app that teaches one learner (A2 → target PTE Academic 79+, exam 31/01/2027) 10 new academic
words a day with SM-2 spaced repetition, bilingual VI+EN, and a daily 08:00 (Vietnam time) email.
Single user now; every learning row has `user_id` so multi-user can come later.

## Stack
Python 3.12 (Vercel runtime; 3.13 works locally) · FastAPI · SQLAlchemy 2 · Jinja2 + vanilla JS ·
SQLite locally, Postgres (Neon free tier) in production · Vercel (Hobby) with Vercel Cron · Gmail SMTP.

## Quick start
- Setup: `./init.sh` (creates .venv, installs pinned deps, imports the word list into local.db)
- Run: `.venv/bin/uvicorn app.main:app --reload` → http://localhost:8000 (no login when APP_KEY is unset)
- Test: `.venv/bin/python -m pytest -q`
- Full check (lint + tests + import + live smoke): `./check.sh`

## Hard constraints (most important first)
- Budget is 0 VND/month: only free tiers (Vercel Hobby, Neon free, Gmail SMTP, dictionaryapi.dev, Gemini free). No paid API, ever, without the user's written OK.
- Never commit secrets. Config only via env vars listed in `.env.example`.
- SRS logic lives in `app/srs.py` as pure functions; keep it DB-free and fully tested.
- Minimum daily review limit is 10 (`learning.MIN_REVIEW_LIMIT`); never allow lower.
- Vercel functions are stateless: no local files written at runtime, prod data only in Postgres.
- Vercel Hobby cron runs at most once a day and may fire anywhere inside the scheduled hour.
- User-facing text is Vietnamese; code, comments and file names are English.

## Layout
- `app/main.py` routes · `app/learning.py` daily batch, queue, answers, stats · `app/srs.py` SM-2
- `app/dictionary.py` enrichment + DB cache · `app/emailer.py` daily email · `app/models.py` tables
- `data/awl_sublists.json` word list · `api/index.py` Vercel entry · `vercel.json` routes + cron

## Session routine
Start: `pwd` → read `claude-progress.md` → read `feature_list.json`, pick the highest-priority unfinished feature
→ `git log --oneline -5` → `./init.sh` → `./check.sh`; if it fails, fix that first.
End: `./check.sh` → update `feature_list.json` and `claude-progress.md` (+ `session-handoff.md` if work is mid-way)
→ note risks → commit.

## Working rules
- One feature `active` at a time. Start the next only when the current one passes `./check.sh` end-to-end.
- Do not mark a feature `passing` just because code exists; record the verification output as evidence.
- Do not change verification rules or delete tests to get green.
- Do not refactor feature B while working on feature A. Repo artifacts beat chat history.
- PDCA: every weekly cycle follows `docs/pdca.md`. Backlog changes go through the Act step.

## Definition of done
Implemented + its `verification` command actually ran and passed + `./check.sh` passes + evidence written
in `feature_list.json` + a fresh clone works with `./init.sh`.

## Detailed docs
- `docs/pdca.md`: weekly Plan-Do-Check-Act cycle, metrics, cycle log. Read at the start of each week.
- `docs/deploy.md`: Neon + Vercel + Gmail setup and env vars. Read before touching deployment or email.
- `DECISIONS.md`: why things are the way they are. Read before reversing a design choice.
