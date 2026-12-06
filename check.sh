#!/usr/bin/env bash
# Full verification: lint + tests + app import + live smoke test. Must pass before marking a feature "passing".
set -euo pipefail
cd "$(dirname "$0")"
.venv/bin/ruff check .
.venv/bin/python -m pytest -q
.venv/bin/python -c "import api.index"
DB=$(mktemp -u /tmp/pte-smoke-XXXX.db)
DATABASE_URL="sqlite:///$DB" .venv/bin/uvicorn app.main:app --port 8765 >/tmp/pte-smoke.log 2>&1 &
PID=$!; trap 'kill $PID 2>/dev/null; rm -f "$DB"' EXIT
for _ in $(seq 30); do curl -sf localhost:8765/healthz >/dev/null && break; sleep 0.3; done
curl -sf localhost:8765/ | grep -q "Từ mới hôm nay"
curl -sf localhost:8765/study | grep -q '"headword": "analyse"'
curl -sf -X POST localhost:8765/api/review -H 'content-type: application/json' -d '{"word_id":1,"answer":"good"}' | grep -q due_on
echo "check OK"
