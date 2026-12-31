# Phase 3 test ledger · 29 December 2026 UTC

Commands are grouped by working directory and repeated invocations. Inspection commands are grouped by purpose. Local paths and shell variables identify temporary test resources only. Source editing and report writing are excluded from the test counts.

## Inspection and baseline

| Result | Commands or probes | Observation |
|---|---|---|
| PASS | git status --short, git status --short --untracked-files=all, ls, wc, cat, head, tail, grep, sed, find and Python inspection of source, reports and installed package signatures | Existing untracked source tree. No configured SAP binding or AI credentials found by environment-name inspection |
| PASS | cf version, cf plugins, cf deploy --help, cf auth --help, mbt --version, mbt validate --help | CLI, multiapps and local MBT available |
| BLOCKED | command -v btp, command -v cds | Neither executable installed |
| PASS | API python -m pip check, python -m pip list, python -m pip freeze, python -m pytest -q | Baseline 17 passed, five warnings |
| PASS | Web node -v, npm ls --depth=0, node --test tests/*.test.mjs, npm run build | Baseline two passed and production build succeeded |

## Backend

Use apps/api with the installed virtual environment activated. For synthetic tests leave SAP settings and bindings unset.

| Result | Commands | Evidence |
|---|---|---|
| FAIL | Initial ruff check --fix app migrations and python -m pytest -q | Two dictionary-style findings and two outdated integration fixtures after stricter authorization. First run 15 passed and two failed. Corrected and rerun |
| FAIL | python -m pytest -q -k scope --tb=short, python -m pytest -q --tb=short and isolated Python import and RSA probes | BAS inherited OPENSSL_CONF and OPENSSL_MODULES caused unavailable provider algorithms. Intermediate runs had 16/17 and 21/22 passing. Reordering imports caused inconsistent crypto behavior and was reverted |
| PASS | env -u OPENSSL_CONF -u OPENSSL_MODULES python -m pytest -q --tb=short | With process-local Python library defaults, intermediate 22 and 23 passed. Final **24 passed in 4.69 seconds**. Nine Pandas frequency and nine xssec datetime warnings. No globally changed settings |
| PASS | python -m pip check and python -m pip install --dry-run --ignore-installed --quiet --retries 1 -r requirements.txt | Installed dependencies consistent and fresh resolution successful. No fresh Python installation claimed |
| PASS | ruff check --fix --unsafe-fixes app tests migrations, ruff format app tests migrations ../../scripts, ruff check app tests migrations ../../scripts, ruff format --check app tests migrations ../../scripts | Reviewed automatic import and dictionary fixes. Final checks clean across 29 files |
| PASS | Python app.openapi() and provider.status() probes | 11 paths. NOT CONFIGURED and inference_enabled false |

Tests exercise real CSV/XLSX processing, limits, duplicates, missing values, owner separation, migrations, reports, missing roles, wrong audience, issuer, tenant, expired and modified signatures. Locally generated ephemeral RSA keys signed test JWTs verified by the installed SAP xssec SDK. No tenant tokens were used. AI testing intercepted OAuth, SDK deployment selection and ChatCompletions.create. Checks include approval, disabled behavior, context minimization, invalid numbers and claims, invalid indices, timeouts, generic errors and deterministic trend, IQR and forecast summaries. No model result was obtained. Forecast regression covers OLS, seasonal and naive comparisons, leakage checks, signed WAPE, zero denominator, MAE, RMSE, higher quantile and coverage.

## PostgreSQL integration

| Result | Commands and setup | Evidence |
|---|---|---|
| PASS | Temporary PostgreSQL 19 pg_ctl start on private socket, Python ThreadPoolExecutor with three migrate calls, TestClient import, engine.dispose and reload | Phase 2 snapshot IDs and digests preserved. Initial Alembic revision recorded. Source values 3 and 5 summed to 8 |
| FAIL | Initial bash /tmp/dp3-storage.sh using inherited BAS OpenSSL configuration | TLS context lacked ciphers |
| FAIL | env -u OPENSSL_CONF -u OPENSSL_MODULES bash /tmp/dp3-storage.sh during TLS fixture preparation | First certificate lacked CA capability. Next attempt used an unsupported ConnectionInfo attribute. Reissued separate CA, client and localhost certificates and verified with pg_stat_ssl |
| PASS | openssl req, openssl x509, pg_ctl restart with loopback-only certificate authentication, then env -u OPENSSL_CONF -u OPENSSL_MODULES bash /tmp/dp3-storage.sh | Final mutual TLS, report migration, source import, snapshot and report reload after pool disposal. Wrong hostname rejected. Production startup failed closed without XSUAA |
| PASS | pg_ctl stop | Temporary PostgreSQL stopped |

To repeat on an authorized disposable database, prepare an orders alias with one numeric column and rows 3 and 5, configure DATABASE_URL, PG_DSN, PG_TABLES and certificate paths, then run `PYTHONPATH=. DATAPILOT_TEST_STORAGE=approved python ../../scripts/check_storage.py` from apps/api. The temporary wrapper also tested connections by unmatched IP and startup without a binding. The script writes QA records. Managed SAP database acceptance remains open.

## Frontend and packaging

| Result | Commands | Evidence |
|---|---|---|
| PASS | npm run lint, node --test tests/*.test.mjs, npm run build, node_modules/.bin/tsc --noEmit in apps/web | Two tests passed. Router token and HTML error handling use fetch doubles. Node emitted a module-type warning |
| PASS | NODE_PATH=/tmp/dp2-check/node_modules LD_LIBRARY_PATH=/tmp/dp2-check/lib FONTCONFIG_PATH=/tmp/fonts CHROMIUM_PATH=/tmp/chromium bash scripts/smoke.sh | Two successful runs of extended Chromium workflow. Real Next and SQLite API, sample import, profile, backtest, disabled AI 503, report creation 201, latest 200, note restoration, download, mobile CSV upload and overflow check. Startup curl retries recovered |
| PASS | npm ci --omit=dev --no-audit --no-fund --fetch-retries=1 in temporary packaged web tree, PORT=3218 node_modules/.bin/next start -H 127.0.0.1 and curl -fsS with retry | Initial packaged frontend installed 89 production packages and served HTTP successfully. Peer warnings recorded. Final report UI verified in local build |
| PASS | mbt validate, mbt build -p cf -t /tmp/dp3-archives, mbt build -p cf, Python ZIP inspection, apps/api/.venv/bin/python scripts/validate_deployment.py mta_archives/*.mtar, sha256sum mta_archives/*.mtar | Two local builds. Final archive contains report migration and Next build ID. Checked role references, router authentication, manifest paths, ports, gates, CI manual rule and excluded filenames. Checked bundled JS for default localhost API |
| NOT RUN | Live SAP OAuth, deployment discovery, model inference, real XSUAA login, key rotation, router CSRF, managed PostgreSQL, CF staging and deployment | No authorization or live configuration. No cloud requests executed |
| NOT RUN | GitLab runner, target buildpack execution, recovery drill, load, penetration, accessibility and full vulnerability scans | Separate acceptance gates |

Do not remove platform security settings in a managed production runtime. Have the platform operator resolve the OpenSSL provider compatibility issue and repeat signed-token and TLS tests under the required runtime policy.
