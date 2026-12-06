# PDCA weekly cycle
One cycle = one week, Monday to Sunday (Vietnam time). The cycle is the backbone of this project:
features are planned, built, checked against real learning data, and the backlog is adjusted.

## Plan (Monday)
- Pick features for the week from `feature_list.json` (set `"cycle": "Wn"`). At most ~4.
- Write the cycle's target metrics in the log below.

## Do (Mon-Fri)
- Build one feature at a time following `AGENTS.md`. Each must pass `./check.sh`.

## Check (Saturday)
- Technical: `./check.sh` green, features have evidence.
- Learning (from the dashboard / `review_logs` table): run `.venv/bin/python scripts/weekly_report.py`
  - Days studied this week (target 7/7) and streak
  - New words introduced vs studied (target 70/70)
  - 30-day retention = % of non-new reviews answered Hard/Good/Easy (target >= 85%)
  - Reviews per day and how many were left undone
- Ask the learner 2 questions: what was annoying? what would help most?

## Act (Sunday)
- Write findings + decisions in the log. Adjust `feature_list.json` priorities, add/remove features.
- Tune parameters if data says so (e.g. retention < 80% → fewer new words or higher review limit).

## Metrics guide
| Signal | Likely action |
|---|---|
| Retention < 80% | lower daily new words to 7, or add quiz mode sooner |
| Many reviews left undone | lower review load, nudge in email |
| Streak broken often | earlier/extra reminder, shorter sessions |

## Cycle log
### W1 (2026-12-07 → 2026-12-13)
- Plan: harness, word list import, flashcard + SM-2, daily email (F01-F06).
- Targets: app deployed and email arriving at 08:00; learner studies >= 5 days; 50+ words introduced.
- Check: _(fill on Saturday)_
- Act: _(fill on Sunday)_
