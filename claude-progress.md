## Verified state
- Repo root: `pte-vocab-daily/` · setup `./init.sh` · verify `./check.sh` (ruff + 22 pytest + live smoke)
- Latest: initial commit, `./check.sh` → "check OK" (2026-12-06)
- Next priority: F06 deploy + real 08:00 email, then W2 plan (F07, F08, F12)
- Blockers: no GitHub repo yet (session could not create one); deploy needs user's Neon URL + Gmail app password

## Session log
### 2026-12-06: W1 bootstrap (harness + F01-F06)
- Done: harness files, AWL sublists 1-3 import, SM-2, daily batch + queue, flashcard UI, dictionary
  enrichment with DB cache, stat tiles, settings (review limit >= 10), daily email + Vercel cron, weekly report.
- Verification: `./check.sh` passed; pytest 22 passed.
- Risks: dictionaryapi.dev and Gmail not reachable from the build sandbox, so tested with mocks only.
  AWL sublists 1-3 typed from the published list; re-verify against source in F07.
- Next: user creates repo + accounts (docs/deploy.md), then verify F06 on Vercel.
