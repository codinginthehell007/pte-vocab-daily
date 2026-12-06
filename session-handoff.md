## Working and verified
- Local app: home (stats + today's 10 words), /study flashcards with SM-2, /settings, /api/cron/daily. `./check.sh` green.

## Changed this session
- Everything (initial build). See claude-progress.md.

## Broken or unverified
- Real email sending (Gmail SMTP) and live dictionary API: only mocked.
- Not deployed to Vercel yet; `vercel.json` includeFiles/rewrites untested on a real deploy.

## Best next step
- F06: deploy per docs/deploy.md, call the cron endpoint with the secret, confirm email arrives and the link
  opens /study logged in. Pass = `{"sent": true}` + email received. Do not change SM-2 or the data model.

## Commands
- Start: `./init.sh && .venv/bin/uvicorn app.main:app --reload`
- Verify: `./check.sh`
- Debug: `DATABASE_URL=sqlite:///./debug.db .venv/bin/python scripts/weekly_report.py`
