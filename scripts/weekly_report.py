"""PDCA 'Check' numbers for the last 7 days. Usage: python scripts/weekly_report.py [YYYY-MM-DD]"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app import learning  # noqa: E402
from app.db import get_engine  # noqa: E402
from app.models import ReviewLog, UserWord  # noqa: E402

end = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else learning.local_today()
start = end - timedelta(days=6)
with Session(get_engine()) as s:
    user = learning.get_user(s)
    logs = s.scalars(select(ReviewLog).where(ReviewLog.user_id == user.id,
                                             ReviewLog.reviewed_on.between(start, end))).all()
    introduced = s.scalars(select(UserWord).where(UserWord.user_id == user.id,
                                                  UserWord.introduced_on.between(start, end))).all()
    old = [r for r in logs if not r.was_new]
    print(f"Week {start} → {end}")
    print(f"Days studied:       {len({r.reviewed_on for r in logs})}/7")
    print(f"New words studied:  {sum(r.was_new for r in logs)} / introduced {len(introduced)}")
    print(f"Reviews answered:   {len(logs)}")
    print(f"Retention (week):   {round(100 * sum(r.quality >= 3 for r in old) / len(old)) if old else '-'}%")
    print(f"Overall stats:      {learning.stats(s, user, end)}")
