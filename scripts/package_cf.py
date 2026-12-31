"""Build allowlisted staging trees outside application data directories."""

import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
kind = sys.argv[1]
src = root / "apps" / kind
dest = src / "cf-stage"
if dest.exists():
    raise SystemExit("Move previous cf-stage directory before rebuilding")
files = {
    "api": ["requirements.txt", ".python-version"],
    "web": ["package.json", "package-lock.json", "next.config.ts"],
}[kind]
dest.mkdir()
for name in files:
    shutil.copy2(src / name, dest / name)
if kind == "api":
    for folder in ("app", "migrations"):
        for path in (src / folder).rglob("*"):
            if path.suffix in {".py", ".sql"}:
                out = dest / path.relative_to(src)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, out)
else:
    for folder in ("public", ".next"):
        shutil.copytree(
            src / folder,
            dest / folder,
            ignore=shutil.ignore_patterns("cache", "dev", ".env*", "*.db", "*.pem"),
        )
