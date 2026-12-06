# Decisions

## 2026-12-06 Word list = Coxhead Academic Word List, sublist order
- Decision: "PTE Academic Word List" implemented as Coxhead's AWL (570 headwords), learned sublist 1 → 10.
- Why: AWL is the standard academic vocabulary list used in PTE prep; sublists are ordered by frequency,
  which matches "prioritise high-frequency words" for an A2 learner. Pearson's own PTE list is a
  collocation list (2,469 items) and better fits later collocation practice.
- Now: sublists 1-3 (180 words, 18 days). Sublists 4-10 added in W2 (F07) from a verified source,
  because the build sandbox could not download the list.

## 2026-12-06 Stack: FastAPI + server-rendered Jinja + vanilla JS on Vercel, Postgres on Neon
- Why: Python requested; no build step for the front end keeps Vercel deploys simple; Neon free tier
  survives serverless (SQLite cannot persist on Vercel). Rejected: Supabase (also fine, but pauses after
  1 week idle on free plan), React SPA (extra toolchain for one user).

## 2026-12-06 Auth = one secret key in the daily link
- Why: single user now. `?key=` once sets an httpOnly cookie for a year. Replace with real accounts
  (email magic link) when multi-user starts; all tables already carry user_id.

## 2026-12-06 SM-2 buttons
- Again=1, Hard=3, Good=4, Easy=5. "Again" re-queues the card at the end of the session.
- New words stop being added when 30+ introduced words are still unstudied, so a missed week does not
  bury the learner. Email still goes out, listing nothing new until the backlog shrinks.

## 2026-12-06 Pronunciation
- Dictionary audio (UK preferred) when available, else browser speech synthesis (en-GB). Both free.

## 2026-12-06 Zalo deferred to W2 (F12)
- Zalo ZNS is paid; Zalo OA free messaging rules need research. Email covers the daily link in W1.
