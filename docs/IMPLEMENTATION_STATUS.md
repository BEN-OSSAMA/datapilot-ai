# DataPilot AI implementation status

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

## Phase 2 · 2026-12-29

| Result | Current status |
|---|---|
| PASS | 17 API tests, two frontend tests, lint, formatting, dependency consistency, build, type checking and Chromium workflow |
| PASS | Local PostgreSQL migrations, import and evidence reload. SDK request boundary, error sanitation and authentication guards checked offline |
| NOT RUN | SAP tenant authentication, deployed router token exchange, managed database TLS, cloud staging and inference |

Local evaluation can continue. Production approval remains open. See [audit](PHASE2_AUDIT_REPORT.md) and [setup](SAP_BTP_MANUAL_SETUP.md). Earlier results below are retained for traceability.

Local vertical slice available. Cloud Foundry deployment remains unverified. For detailed limitations, scientific methodology, SAP setup and exact deployment commands see [the development report](FINAL_DEVELOPMENT_REPORT.md).

| Area | Implemented | Partial or missing |
|---|---|---|
| Dashboard | Next.js, TypeScript, UI5 React controls, Horizon-style layout, ECharts, responsive overview | Mixed native and UI5 controls. No formal accessibility audit |
| Explorer | CSV, first-sheet XLSX, saved SQLite snapshots, 25-row preview, synthetic sample | PostgreSQL aliases implemented with read-only transactions. Local PostgreSQL passed. Managed TLS pending. No pagination or legacy XLS |
| Discovery and KPIs | Type inference, missing and distinct counts, duplicate rows, source digest, numeric aggregates and calculation policy | No semantic type overrides, joins or custom KPI editor |
| Forecast | Next period, OLS, two baselines, chronological selection and holdout, MAE, RMSE, WAPE, interval coverage | Small evaluation windows, no multi-step forecast |
| AI analyst | SAP SDK adapter, question plus aggregate context, explicit disabled and failure responses | No authenticated inference evidence or automatic fact checking |
| Decision center | User note and evidence JSON download | No server-side decision history, signing or approvals |
| Operations | SQL migration runner, FastAPI contracts, XSUAA guard, manifest, role descriptor, GitLab verification jobs | Missing login router, secret provisioning, deployment automation and operational hardening |

## Historical verification ledger before Phase 2

| Result | Check and evidence |
|---|---|
| FAIL | Initial pytest run had 8 passing cases and one preview validation failure. Missing cells became NaN. Fixed with explicit null conversion |
| FAIL | Initial Ruff checks identified import, exception handling and dependency default issues. Corrected or scoped to sanitized integration boundaries |
| PASS | Final pytest run had 12 passing cases including CSV, XLSX, formula rejection, invalid files, limits, missing cells, evidence reload, migration rerun, ownership, disabled AI, irregular dates and forecast evaluation |
| PASS | Forecast tests covered synthetic linear and seasonal series, zero denominator, short history, missing values and future shock isolation. Five Pandas warnings concern a future infer_freq return type |
| PASS | Mocked XSUAA scope and zone checks, missing binding rejection and mocked PostgreSQL SQL, read-only and TLS settings. These are part of the 12 cases |
| PASS | Ruff check and format check on app and tests, pip check, OpenAPI path generation |
| PASS | ESLint, Next production build and TypeScript no-emit check with installed dependencies |
| FAIL | Initial browser launches lacked shared libraries and fonts. Further attempts encountered occupied ports and a startup race |
| PASS | Chromium via Playwright using temporary Sparticuz binaries, shared libraries and font configuration. Production Next on 3107 with real temporary SQLite API on 8107. Checked synthetic import, explorer, forecast, expected disabled AI HTTP 503, downloaded report contents and second CSV upload at 390px with no horizontal page overflow |
| PASS | Parsed manifest and GitLab YAML and XSUAA JSON locally. CF CLI version check only |
| FAIL | Direct SAP SDK initialization probe reported missing credentials before inference |
| NOT RUN | Live AI Core inference, live JWT validation, SAP router login, PostgreSQL import and persistence |
| NOT RUN | Cloud Foundry staging, deployment, GitLab runner, clean dependency reinstall, penetration, load and accessibility tests |

## Historical next steps

Run the two commands in the [README](../README.md) from separate terminals. Use synthetic data only in the unauthenticated local environment. For production, provision XSUAA and an authenticated router, configure persistent PostgreSQL, enforce ingestion limits at the gateway, establish retention and review AI data sharing. Run the deployment and validation sequence in the development report in a test space first.
