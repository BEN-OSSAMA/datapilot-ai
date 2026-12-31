#!/bin/bash
set -eu
tmp=$(mktemp -d)
(cd apps/api && DATABASE_URL="sqlite:///$tmp/test.db" AI_CORE_ENABLED=false WEB_ORIGIN=http://localhost:3107 APP_ENV=development exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8107) >"$tmp/api.log" 2>&1 &
api=$!
(cd apps/web && exec node_modules/.bin/next start -p 3107 -H 127.0.0.1) >"$tmp/web.log" 2>&1 &
web=$!
trap 'kill "$api" "$web" 2>/dev/null || true; echo "Logs in $tmp"' EXIT
curl -fsS --retry 10 --retry-connrefused --retry-delay 1 http://localhost:8107/health
curl -fsS --retry 10 --retry-connrefused --retry-delay 1 http://localhost:3107/ >/dev/null
kill -0 "$api"
kill -0 "$web"
node scripts/browser.cjs
