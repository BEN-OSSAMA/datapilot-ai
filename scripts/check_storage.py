"""Opt-in TLS check against a dedicated QA database with a known orders view."""

import os

import psycopg

from app.core.database import engine, migrate, query
from app.main import load, save
from app.modules.connectors.ingest import postgres
from app.modules.reporting.archive import Decision, archive, latest

if os.getenv("DATAPILOT_TEST_STORAGE") != "approved":
    raise SystemExit(
        "Set DATAPILOT_TEST_STORAGE=approved for a disposable database only"
    )
migrate()
migrate()
assert query("SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()")[0]["ssl"]
with psycopg.connect(os.environ["PG_DSN"], sslmode="verify-full") as conn:
    assert conn.execute(
        "SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()"
    ).fetchone()[0]
data = save("qa", "orders", postgres("orders"))
assert data.kpis[0].total == 8
record = archive(Decision(decision="review"), load(data.id, "qa"))
engine.dispose()
assert latest(load(data.id, "qa"))["id"] == record["id"]
assert load(data.id, "qa")[0] == data
print("PASS TLS, migration, import, snapshot reload")
