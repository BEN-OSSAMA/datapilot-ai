# Phase 2 baseline · 2026-12-29 UTC

The supplied main branch had no commits. Source files, previous reports, CI and deployment files were untracked. No historical Git diff or release tag could be established. The existing ignored SQLite file and installed environments were retained. All test writes used disposable databases.

Reviewed README, IMPLEMENTATION_STATUS, FINAL_DEVELOPMENT_REPORT, scripts, GitLab jobs, both app trees, migration and deployment descriptors. The starting system was Next 16.5.3 with UI5 and ECharts on Node 24.22.2, FastAPI on Python 3.13.1 with SQLAlchemy and an initial snapshots migration. Production routing and service provisioning were external.

| Baseline | Observation |
|---|---|
| PASS | Existing pytest suite rerun before edits, 12 passed in 8.08 seconds, five Pandas frequency warnings |
| FAIL | Two-column workbook with a missing final cell produced a one-cell data row and failed rectangular validation |
| FAIL | Browser harness lacked Playwright in the workspace. Temporary Chromium initially lacked NSS and NSPR |
| NOT RUN | Previous reports recorded successful browser and static checks. Those historical results were excluded from the new baseline count |
| NOT RUN | Previous PostgreSQL and scope checks used doubles. No previous live SAP evidence was available |

The original forecast chart truncated sub-minute timestamps. The frontend assumed JSON even for login pages. Production database checks depended on CF presence and accepted an unverified PostgreSQL URL. Startup migrations had no serialization. The web build required manual selection of a same-origin API and had no router token exchange. See [audit results](PHASE2_AUDIT_REPORT.md).
