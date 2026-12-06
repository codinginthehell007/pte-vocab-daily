#!/usr/bin/env bash
# Set up a clean dev environment and verify it. Safe to run repeatedly.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
[ -d .venv ] || "$PY" -m venv .venv
.venv/bin/pip install -q --disable-pip-version-check -r requirements-dev.txt
.venv/bin/python scripts/import_words.py
echo "init OK. Run: .venv/bin/uvicorn app.main:app --reload   then open http://localhost:8000"
