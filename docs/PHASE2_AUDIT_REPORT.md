# DataPilot AI technical audit · 2026-12-29

**Release decision — local evaluation only.** An authorized test space must demonstrate identity, router, managed database and operational controls before customer data is admitted. AI should remain disabled pending a separate review.

## Findings and corrections

| Priority | Finding | Change and residual risk |
|---|---|---|
| High | Local storage fallback and weak transport configuration outside CF | Production and CF require the psycopg URL and explicit verify-full. Validate hostname, trust roots and actual TCP negotiation in the target service |
| High | Browser writes lacked router CSRF handling | Empty API base now requests a fresh token from GET /api/sources before each write and fails closed on missing tokens. Same-origin build required. No router is bundled |
| High | Ambiguous authentication bindings and identity length | Exactly one XSUAA binding with xsappname required. Reject ambiguous zones and owner keys over 256 characters. Login reuse and multiple identity providers still need policy review |
| Medium | Concurrent startup could race migration inserts | PostgreSQL transaction advisory lock and migration 002 for owner and creation-time index. Review index build time and table locking before rollout |
| Medium | Misconfigured source map could disclose unexpected keys or raise unhandled errors | Validate alias and schema/table pair, return generic 503, cap statement duration at 15 seconds. Each authorized analyst still sees every alias |
| Medium | Sparse XLSX rows rejected | Pad absent trailing cells to header width. Extra cells and malformed CSV remain invalid |
| Medium | UI lost timestamp precision and could overwrite newly imported list items | Retain complete ISO labels, merge late initial lists by ID, handle HTML response errors. Separate race and chart visual regression tests remain open |
| Medium | Blank AI inputs and whitespace outputs | Trim and validate questions, reject empty provider text, retain generic integration errors. OpenAPI UI and schema routes limited to unbound development |

## Execution ledger

| Result | Scope and evidence |
|---|---|
| PASS | 17 pytest cases including parameterized malformed files, CSV and workbook ingestion, duplicate and null policy, size and origin checks, owner isolation, reload, access failures, AI boundaries and forecasting |
| PASS | Ruff lint and format across 19 files, pip check, generated OpenAPI with seven paths |
| PASS | Local PostgreSQL 19.0 from temporary embedded distribution, private Unix socket. Three parallel migrate calls succeeded. Imported public.orders through the actual API server cursor using values 3 and 5. KPI total was 8. Disposed the pool and reopened the same evidence in another TestClient lifespan |
| PASS | Production import probes rejected SQLite and sslmode=require, accepted verify-full configuration with schema routes disabled. No network connection in these probes |
| PASS | Malformed bearer rejected with 401 using installed xssec and incomplete test binding. Scope denial, zone isolation and connector SQL/options also exercised with doubles |
| PASS | SAP SDK 7.6.0 ChatCompletions.create signature bound to captured adapter arguments. Forced provider exception produced sanitized 502. Only question and KPI objects were passed as user content. Disabled API returned 503 |
| PASS | Two Node tests using isolated fetch doubles for router token requirements, multipart headers and non-JSON sign-in errors. ESLint, production Next build and TypeScript no-emit passed |
| PASS | Playwright and temporary Chromium against real production Next and temporary SQLite API. Synthetic 70-row import, profile, forecast, expected disabled AI 503, JSON download with decision and three holdout scores excluding preview, second CSV import and 390px overflow check |
| PASS | Parsed CI and manifest YAML plus role JSON, resolved both app paths and checked Analyze scope. Static checks only |
| FAIL | Intermediate Ruff import ordering and first AI test setup. Lazy chat initialization required credentials. Corrected imports and intercepted the client before initialization for the offline contract check. Final reruns passed |
| NOT RUN | Real SAP inference, authenticated success response, signed tenant tokens, browser SSO and live router CSRF, managed PostgreSQL TLS, restart after database server failure, backup restore |
| NOT RUN | CF staging or push, GitLab runner, clean environment reinstall, dependency vulnerability scan, load, penetration, accessibility and cross-browser suites |

The six Pandas warnings concern a future infer_freq return type. Node reported module type detection for direct TypeScript import. Neither interrupted testing. Temporary browser tooling used NODE_PATH, CHROMIUM_PATH, LD_LIBRARY_PATH and FONTCONFIG_PATH. See [reproduction commands](FINAL_DEVELOPMENT_REPORT.md). No credentials or generated AI answers are included.

## Mathematical checks

For signed observations −2, 0, 3 and predictions 1, 4, 3, absolute errors are 3, 4, 0. Tests confirmed MAE 7/3, RMSE √(25/3) and WAPE 140%. All-zero actuals return null WAPE. A ramp from 0 to 49 selected OLS and forecast 50. A repeating seven-step cycle selected seasonal naive. A final-window shock preserved ranking inputs, radius and first held-out prediction and yielded zero coverage.

A separate deterministic series used NumPy polynomial fitting and direct lag indexing to recompute the selected model's validation errors. The higher 0.8 quantile over ten values is the ninth ordered error. Inclusive holdout hits divided by ten matched the API. Selection and radius share ten origins. This can bias the range, and overlapping expanding histories limit independence. No future probability or business accuracy follows from these checks.

## Outstanding engineering risks

Use approved data only after implementing ingress byte limits before multipart parsing, throttling, malware controls, retention and deletion, audit logging, and recovery drills. Limit source view width and cell sizes at the database. A cursor can receive large rows before application checks. Review analyst-wide permissions, floating-point totals, numeric identifier inference and editable unsigned exports. Benchmark large histories, pagination and connection limits. Record a versioned source baseline before release. See [manual gates](SAP_BTP_MANUAL_SETUP.md).
