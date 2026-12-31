# DataPilot AI Phase 3 implementation · 29 December 2026

**Decision — ready for controlled local evaluation and QA preparation. Production release remains blocked.** No CF resources, service keys, bindings, live AI requests or deployments were created. See the [baseline](PHASE3_BASELINE.md), [results](PHASE3_TEST_RESULTS.md) and [ordered acceptance gates](MANUAL_ACTIONS_CHECKLIST.md).

## Implemented behavior

- **AI Core — NOT CONFIGURED.** Server-only binding and OAuth adapter with resource group, model and optional deployment selection, separate operator status and gated metadata probe, timeouts, limited metadata retries and no automatic inference retries. See [AI setup](SAP_AI_CORE_CONFIGURATION_GUIDE.md). The native SDK chat adapter requires JSON support. Orchestration-specific policies remain an external compatibility decision.
- **Analyst.** The server verifies snapshot ownership and content approval, classifies questions locally, computes totals and summary statistics or reruns the backtest, and supplies anonymous facts. The model may select one fact and an approved action. Output validation rejects invented numbers, unknown fields, unsupported claims and invalid references. No generated instructions execute. The conservative vocabulary limits free-form interpretation. A suggestion can still be irrelevant.
- **XSUAA.** Dedicated tenant binding, SDK verification, issuer, audience, expiry and zone checks, separate Analyze and IntegrationAdmin scopes. Local development is shared and restricted to unbound development mode. Existing authenticated zone/login records require verified mapping to the new zone/origin/subject owner key. No legacy ownership was reassigned. Signed synthetic tests passed with isolated OpenSSL settings. Live login, logout, issuer mapping and key rotation remain unverified.
- **PostgreSQL.** Explicit verified TLS and finite pools, transactional Alembic upgrade from the previous ledger, immutable report inserts and owner-scoped latest retrieval. Save is explicit. The saved forecast is recomputed, with AI responses and previews excluded. Browser download remains available. Local mutual TLS and reload passed. Managed service, backup restore, retention and deletion still require acceptance.
- **Cloud Foundry.** Existing two-app architecture preserved. Runtime port commands, HTTP checks, production guards, route-template logging, protected optional CI stages and existing-service MTA prepared. The router descriptor requires a separately managed runtime. The archive contains no provisioned service instances. See [deployment guide](CLOUD_FOUNDRY_DEPLOYMENT_GUIDE.md).

## File inventory

The workspace had no committed base. This inventory records work by path rather than claiming a Git diff.

| Area | Added or updated files |
|---|---|
| Project | .env.example, .gitignore, .gitlab-ci.yml, mta.yaml |
| API runtime | apps/api/.cfignore, .python-version, requirements.txt, app/main.py, app/core/database.py, security.py and logging_config.py |
| Features | apps/api/app/modules/ai_agent/analyst.py and provider.py, app/modules/reporting/archive.py |
| Schema and tests | apps/api/migrations/README.md, env.py, versions/0001_snapshots.py and 0002_reports.py, tests/test_flow.py |
| Web | apps/web/.cfignore, .gitignore, package.json, package-lock.json, eslint.config.mjs, tsconfig.json, src/app/workspace.tsx |
| Deployment | deployment/manifest.yml, xs-security.json, xs-app.json, scripts/browser.cjs, package_cf.py, validate_deployment.py and check_storage.py |
| Documentation | Phase 3 baseline, implementation and test reports, AI and CF guides, manual checklist, implementation status and final development report |

## Verification and release risks

24 API tests and two web tests passed. Chromium verified the import, forecast, disabled AI, report save and reload, export and mobile upload. Ruff, pip checks, ESLint, TypeScript, Next production build and MBT packaging passed. BAS OpenSSL defaults caused failures for signed JWTs and TLS. Process-local library defaults passed. Target provider compatibility must be established before deployment. Tests with controlled SDK responses establish request and validation behavior only.

The local archive is mta_archives/datapilot-ai_0.3.0.mtar, SHA-256 2c37f82743fde83a469b2b0e5e679f80cdb3ca36d4b9c3aa0433ffe5320dd546. It is an ignored build artifact. Verify checksums again after any rebuild.

Keep AI disabled until governance approval. Digest approvals are global to identical normalized content and aggregate data can be sensitive. No automatic PII classifier, role-specific source permissions, immutable audit ledger, malware scanner, automatic deletion or rate limiter is included. Uploaded workbooks require gateway limits. Reporting exposes latest retrieval only. Configure backups, secret rotation and redacted observability. Prior forecast limitations still apply, especially the small validation and holdout windows.

Maintainability priorities are a clean versioned baseline, reproducible target runtime, breaking up the growing integration test file, generating web contracts from OpenAPI and adding real router acceptance to a protected QA pipeline. Watch Pandas and xssec deprecations. The supplied tree remains uncommitted.

## Recommended milestone

Run an authorized QA acceptance cycle in the order specified by the [checklist](MANUAL_ACTIONS_CHECKLIST.md). Confirm entitlements first, then identity and ownership, storage and recovery, approved staging, router and authorization tests, optional AI resource configuration, approved probe, separately approved synthetic inference and operational sign-off. No live step is implied by this report.
