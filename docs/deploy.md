# Deploy (all free tiers)

## 1. Database: Neon
1. Sign up at https://neon.tech (free plan) → create project `pte-vocab` (region Singapore, closest to VN).
2. Copy the connection string (`postgresql://...?sslmode=require`) → this is `DATABASE_URL`.
3. Tables are created automatically on first request; words are imported on first page load.

## 2. Email: Gmail SMTP
1. Google Account → Security → turn on 2-Step Verification.
2. https://myaccount.google.com/apppasswords → create an app password named "PTE Vocab".
3. `SMTP_USER` = your Gmail, `SMTP_PASSWORD` = the 16-char app password, `MAIL_TO` = where to receive.

## 3. Hosting: Vercel (Hobby)
1. https://vercel.com/new → import the GitHub repo `pte-vocab-daily` (framework: Other).
2. Environment variables (Production): everything in `.env.example`.
   - `APP_KEY`, `CRON_SECRET`: long random strings, e.g. `python3 -c "import secrets;print(secrets.token_urlsafe(24))"`
   - `BASE_URL`: the deployed URL, e.g. `https://pte-vocab-daily.vercel.app`
3. Deploy. Open `$BASE_URL/?key=$APP_KEY` once in your browser (sets a 1-year cookie).
4. Cron: `vercel.json` schedules `/api/cron/daily` at `0 1 * * *` UTC = 08:00 Vietnam time.
   Hobby crons may fire any time within 01:00-01:59 UTC (08:00-08:59 VN).

## Verify after deploy
```bash
curl -s $BASE_URL/healthz                                            # {"ok":true}
curl -s -H "Authorization: Bearer $CRON_SECRET" $BASE_URL/api/cron/daily  # {"sent":true,...} and an email arrives
```
Note: calling the cron endpoint picks today's 10 words (same 10 all day), so a manual test is safe.
