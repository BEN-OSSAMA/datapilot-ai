import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from .security import development

url = os.getenv("DATABASE_URL") or "sqlite:///datapilot.db"
if not development():
    parsed = make_url(url)
    if (
        not parsed.host
        or parsed.host.startswith("/")
        or not parsed.database
        or "host" in parsed.query
        or parsed.drivername != "postgresql+psycopg"
        or parsed.query.get("sslmode") != "verify-full"
    ):
        raise RuntimeError(
            "Configure persistent PostgreSQL DATABASE_URL with sslmode=verify-full"
        )
options = (
    {
        "pool_size": 5,
        "max_overflow": 3,
        "pool_timeout": 10,
        "pool_recycle": 900,
        "connect_args": {"connect_timeout": 5},
    }
    if url.startswith("postgresql+psycopg:")
    else {}
)
engine = create_engine(url, pool_pre_ping=True, hide_parameters=True, **options)


def migrate():
    with engine.begin() as c:
        if c.dialect.name == "postgresql":
            c.execute(text("SELECT pg_advisory_xact_lock(18365122)"))
        cfg = Config()
        cfg.set_main_option(
            "script_location", str(Path(__file__).parents[2] / "migrations")
        )
        cfg.attributes["connection"] = c
        command.upgrade(cfg, "head")


def query(sql, **params):
    with engine.begin() as c:
        result = c.execute(text(sql), params)
        return result.mappings().all() if result.returns_rows else []


if __name__ == "__main__":
    migrate()
