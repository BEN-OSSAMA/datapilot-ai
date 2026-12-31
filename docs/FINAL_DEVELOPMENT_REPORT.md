# DataPilot AI development report

## Phase 3 · 29 December 2026

**Local verification passed with a BAS OpenSSL environment caveat. SAP acceptance pending.** The [implementation report](PHASE3_IMPLEMENTATION_REPORT.md) and [test ledger](PHASE3_TEST_RESULTS.md) supersede earlier integration and deployment guidance.

| Result | Current evidence |
|---|---|
| PASS | 24 backend tests with process-local OpenSSL defaults, two frontend tests, Chromium, forecast regressions, local PostgreSQL mutual TLS and persisted reports |
| PASS | Locally signed XSUAA test tokens, offline SAP SDK contracts, production builds and local two-module MTAR |
| FAIL | Inherited BAS OpenSSL provider settings failed signed-token and database TLS checks. Target runtime verification required |
| NOT RUN | Live AI Core, tenant login, application router, managed database, GitLab runner and cloud deployment |

AI Core is **NOT CONFIGURED**. Use the [AI guide](SAP_AI_CORE_CONFIGURATION_GUIDE.md), [deployment guide](CLOUD_FOUNDRY_DEPLOYMENT_GUIDE.md) and [manual checklist](MANUAL_ACTIONS_CHECKLIST.md). Review old authenticated ownership before upgrading. The application now stores explicitly saved reports and sends only sanitized intent and calculated facts for approved AI requests.

## Historical records through Phase 2

The following sections describe earlier behavior. Use Phase 3 instructions for all new service configuration and rollout decisions.

## Phase 2 outcome · 2026-12-29

The existing applications now handle sparse workbook rows, preserve full chart timestamps and handle login response errors. The empty API base enables router CSRF token fetching. Production requires verified PostgreSQL configuration. Migration 002 indexes snapshot history and PostgreSQL migration writers serialize. XSUAA binding validation and AI input and output checks were tightened.

**PASS** for 17 API and two web tests, static checks, Chromium workflow and local PostgreSQL integration. **NOT RUN** for live SAP, managed TLS, router and cloud deployment. Review [baseline](PHASE2_BASELINE.md), [audit and intermediate failures](PHASE2_AUDIT_REPORT.md) and [manual setup](SAP_BTP_MANUAL_SETUP.md) before release.

## Delivered workflow

The existing Next.js App Router and FastAPI applications remain in place. The Python modular monolith separates connectors, discovery, analytics, forecasting, AI and evidence contracts. FastAPI publishes Pydantic OpenAPI schemas. The browser has corresponding handwritten TypeScript types. The UI uses a Fiori-style shell, UI5 React ThemeProvider and buttons, native inputs and tables, and ECharts. This is a mixed implementation without formal Fiori certification.

Use the [implementation status and verification ledger](IMPLEMENTATION_STATUS.md) for individual PASS / FAIL / NOT RUN results, fixes and outstanding integrations.

The API stores immutable snapshots as normalized Pandas split JSON with an owner, UUID, UTC creation time and SHA-256 digest. The digest identifies normalized content, so different filenames can share it. This is neither a signature nor a hash of the original file. SQLAlchemy runs numbered forward-only SQL files on startup. Users can reopen snapshots and retrieve the first 25 records, inferred kinds, distinct counts, missing values and exact duplicate row counts. Text is trimmed. Empty fields become null. The numeric heuristic can classify identifiers as measures. It accepts finite values up to 10^15 in magnitude. KPI calculations use floating point and include duplicates. Verify units and identifier semantics before relying on sums. The interface rounds to four decimal places and JSON retains additional precision.

Decision center exports a browser-generated JSON file with a human note, source metadata, aggregates, field profiles and any current forecast and unverified model answer. It omits preview rows. It is editable and may contain sensitive information. There is no approval workflow, signed audit trail, saved decision history or server-side report archive.

## Forecast interpretation

The supported horizon is one observation. Choose a numeric field, ISO timestamp field and period p from 2 through 365. The API sorts timestamps in UTC and requires inferred regular frequency, no missing observations and at least 20 + max(10, 2p) rows. It does not impute or aggregate repeated timestamps. Check that the inferred next timestamp fits the business calendar.

Each rolling origin fits a statsmodels linear trend against observation number and compares it with last-value and seasonal-lag predictions. Every prediction uses only earlier rows. The penultimate ten origins determine the lowest MAE model, with ties favoring the first listed model. The same ten absolute errors set a fixed symmetric radius using NumPy quantile 0.8 with higher interpolation. Model selection and calibration share data, which can make intervals optimistic. The final ten origins assess all models with expanding histories. Coverage counts actuals inside the selected model's inclusive bounds divided by ten. The next estimate refits on the entire history. These ranges can collapse to zero or extend below zero. Ten checks give limited evidence and no guarantee of future coverage.

MAE averages absolute errors. RMSE is the square root of mean squared errors. WAPE is 100 times total absolute error divided by total absolute actuals, with null for a zero denominator. Metrics use scikit-learn and NumPy. No business dataset accuracy, causal inference or model confidence is asserted. Multi-step intervals, covariates and drift monitoring remain open.

## Reproduce locally

Use Python 3.13 and Node 24. Follow the root README for startup. For a fresh checkout run these from the root, using separate subshells. The installed workspace already has dependencies.

```bash
(cd apps/api && python3.13 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt)
(cd apps/web && npm ci)
(cd apps/api && .venv/bin/python -m app.core.database)
(cd apps/api && .venv/bin/python -m pip check && .venv/bin/ruff check app tests && .venv/bin/ruff format --check app tests && .venv/bin/python -m pytest -q)
(cd apps/web && npm run lint && node --test tests/*.test.mjs && npm run build && node_modules/.bin/tsc --noEmit)
```

For the production browser check use a machine with Chromium libraries, free ports 8107 and 3107, default local API URL and no CF bindings. Playwright redirects the default API requests from port 8000 to 8107 without mocking response data. The script starts temporary services and uses a separate SQLite database.

```bash
npm install --prefix /tmp/dp-browser playwright
/tmp/dp-browser/node_modules/.bin/playwright install chromium --only-shell
NODE_PATH=/tmp/dp-browser/node_modules bash scripts/smoke.sh
```

## Manual services and security

Supply environment variables to the API process. The root example is a template and is not automatically loaded. For an external PostgreSQL source provision a dedicated login with only schema usage and SELECT on reviewed reporting views. Set server statement timeouts and a trusted CA. Use the libpq connection string PG_DSN and a JSON map such as PG_TABLES='{"orders":["reporting","orders"]}'. Every analyst can import all configured aliases. The connector uses verified TLS, a read-only transaction, quoted identifiers and a limited server cursor. Never use application database credentials for the connector. No user SQL or user DSN is accepted.

For SAP Generative AI Hub provision an AI Core deployment compatible with chat completions. Configure AICORE_AUTH_URL, AICORE_CLIENT_ID, AICORE_CLIENT_SECRET, AICORE_BASE_URL and AICORE_RESOURCE_GROUP through a secret manager. Set AI_MODEL to the deployed model name and AI_CORE_ENABLED=true after data governance approval. Questions, column names and numeric aggregates are sent. There is no automatic grounding verification or PII redaction. Review prompts, response safety, timeouts, costs and resource group access before enabling.

Development mode without CF bindings bypasses authentication. Outside development the API expects VCAP_SERVICES XSUAA credentials, a bearer token, an Analyze scope and a zone and login. Owner isolation currently depends on zone and login stability. Validate identity lifecycle and account reuse. Use an authenticated application router, enforce request limits before multipart processing and restrict access to docs. The browser sends a custom POST header and the API checks supplied origins. These controls do not replace authentication or router CSRF protection.

Only UTF-8 comma CSV and first-sheet XLSX are supported. Limits include 4 MB raw, 10,000 rows, 50 columns, 4,096 characters per cell, 200 ZIP members and 12 MB declared expansion. Worksheet formulas and errors are rejected. No malware scan, isolated parsing worker, comprehensive hostile workbook protection, request throttling, retention controls, deletion API or application-level encryption is provided. Add these, database backups and audit logging before real customer use.

## Cloud Foundry readiness

Preparation only. GitLab CI defines API and web checks. The manifest expects prebuilt web output, one API instance, XSUAA and externally configured PostgreSQL. There is no bundled login router or automated deployment. Configure a dedicated XSUAA instance and assign the Analyst role through a role collection. Choose a unique xsappname if necessary. Reserve an HTTPS application router origin, register its login callback and configure authenticated routes for /api/* to the API with token forwarding and all other paths to the web app. Verify the implemented client token exchange with the router before enabling browser writes. The frontend does not acquire tokens directly.

Run these preparation commands only in an authorized test space with CF_API, CF_ORG, CF_SPACE and WEB_ORIGIN exported. WEB_ORIGIN must be the router origin without a trailing slash. Empty NEXT_PUBLIC_API_URL builds same-origin requests. Rebuild with the local default before rerunning local tests.

```bash
cf login -a "$CF_API" -o "$CF_ORG" -s "$CF_SPACE" --sso
cf create-service xsuaa application datapilot-auth -c deployment/xs-security.json
cf service datapilot-auth
(cd apps/web && NEXT_PUBLIC_API_URL='' npm run build)
cf push -f deployment/manifest.yml --var "web_origin=$WEB_ORIGIN" --no-start
```

Before starting, provision a persistent internal PostgreSQL schema, inject DATABASE_URL using a protected environment mechanism with the postgresql+psycopg:// driver and verified TLS, and review staging logs, buildpack versions and quotas. Keep secrets out of Git and command history. PostgreSQL migration writers use a transaction advisory lock. Back up before upgrades because there is no downgrade path.

```bash
cf start datapilot-api
cf start datapilot-web
cf app datapilot-api
cf app datapilot-web
cf logs datapilot-api --recent
```

Map the resulting routes in the router. Validate login, cross-user isolation, denied scopes, restart persistence, TLS, import limits and AI responses against approved evidence. Test backups and recovery before any production rollout.
