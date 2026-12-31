"""Local cross-checks, no CF login or network requests."""

import io
import json
import sys
import zipfile
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]
d = root / "deployment"
apps = yaml.safe_load((d / "manifest.yml").read_text())["applications"]
modules = yaml.safe_load((root / "mta.yaml").read_text())["modules"]
assert (
    [m["name"] for m in modules]
    == [a["name"] for a in apps]
    == ["datapilot-api", "datapilot-web"]
)
for a, m in zip(apps, modules, strict=True):
    assert (d / a["path"]).resolve() == root / m["path"]
    for entry in (a, m["parameters"]):
        assert "$PORT" in entry["command"] and entry["health-check-type"] == "http"
assert apps[0]["services"] == ["datapilot-auth"]
for settings in (apps[0]["env"], modules[0]["properties"]):
    assert settings["APP_ENV"] == "production"
    assert settings["AI_ALLOW_PROBE"] == settings["AI_CORE_ENABLED"] == "false"
assert apps[1]["env"]["NEXT_PUBLIC_API_URL"] == ""
security = json.loads((d / "xs-security.json").read_text())
scopes = {s["name"] for s in security["scopes"]}
assert scopes == {"$XSAPPNAME.Analyze", "$XSAPPNAME.IntegrationAdmin"}
assert {r["scope-references"][0] for r in security["role-templates"]} == scopes
routes = json.loads((d / "xs-app.json").read_text())["routes"]
assert routes[0]["csrfProtection"] and routes[0]["destination"] == "datapilot-api"
assert all(r["authenticationType"] == "xsuaa" for r in routes)
ci = yaml.safe_load((root / ".gitlab-ci.yml").read_text())
assert ci["deploy_qa"]["rules"][0]["when"] == "manual"
if len(sys.argv) > 1:
    with zipfile.ZipFile(sys.argv[1]) as archive:
        for app, required in zip(
            apps,
            ["migrations/versions/0002_reports.py", ".next/BUILD_ID"],
            strict=True,
        ):
            with zipfile.ZipFile(
                io.BytesIO(archive.read(app["name"] + "/cf-stage/data.zip"))
            ) as z:
                assert required in z.namelist()
                for path in z.namelist():
                    assert not any(
                        s in path
                        for s in (
                            ".env",
                            ".venv/",
                            ".db",
                            ".key",
                            ".pem",
                            "node_modules/",
                        )
                    )
                    if path.endswith(".js"):
                        assert b"http://localhost:8000" not in z.read(path)
print("PASS deployment consistency")
