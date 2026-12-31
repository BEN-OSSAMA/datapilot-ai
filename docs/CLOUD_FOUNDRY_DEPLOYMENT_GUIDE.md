# Cloud Foundry QA deployment guide

**Local archive built. Cloud staging and live security remain unverified.** Follow [manual gates](MANUAL_ACTIONS_CHECKLIST.md) in order. All cloud operations require explicit authorization. Use one deployment method per environment.

## Local build

From a clean checkout with Python 3.13, Node 24, Make, MBT, Python dependencies and web dependencies installed, run the following locally.

```bash
mbt validate
mbt build -p cf
apps/api/.venv/bin/python scripts/validate_deployment.py mta_archives/*.mtar
```

The build stages allowlisted Python source, migrations and runtime files, plus prebuilt Next output, public assets and package metadata. Use a fresh checkout for repeat builds or move generated apps/api/cf-stage and apps/web/cf-stage outside the tree first. Existing staging folders stop packaging to avoid mixing outputs. The web build embeds an empty API base. For the local browser harness rebuild with the default localhost base. Keep .env files, user content and keys out of public and build directories.

## Deployment options

- MTA uses an existing datapilot-auth instance. After approval, target the designated QA org and space, inspect the archive and use the multiapps deploy command with --no-start. Supply WEB_ORIGIN, database settings and trust material before API startup. The descriptor contains no credentials.
- The alternative deployment/manifest.yml uses relative app paths. Build web with NEXT_PUBLIC_API_URL empty, provide the web_origin manifest variable and stage with --no-start only after approval. Keep the two random routes private behind the approved router where possible. Do not mix the two methods.
- GitLab verifies API, web and descriptors. Optional packaging needs a protected ref, ENABLE_QA_PACKAGE=true and a trusted datapilot-btp runner with MBT, Make, Node, Python, PyYAML, CF CLI and multiapps. Protect datapilot-qa with required reviewers. The manual deploy job checks APPROVED_QA_COMMIT against the pipeline SHA. Restrict CF_QA_API, CF_QA_ORG, CF_QA_SPACE and masked CF_USERNAME and CF_PASSWORD to QA deployment. Use an ephemeral isolated runner and a least-privilege client. Verify the target independently before approving. No live job has run.

## Runtime and identity

Verify Python 3.13.x and Node 24.x support on the target buildpacks. Local execution cannot confirm the platform inventory. Both commands use PORT. API memory/disk are 2G/3G and web 1G/2G. HTTP health endpoints are /health and /. Readiness also requires a working authenticated database call. The API logs method, route template, status and elapsed time to the platform logger with default access logging disabled. Configure platform redaction, retention, alerts and rate limits.

Supply a separately managed SAP application router with deployment/xs-app.json, the same dedicated XSUAA binding, registered HTTPS redirect and two HTTPS destinations. Name them datapilot-api and datapilot-web. Enable forwardAuthToken only for the API. Preserve the /api prefix, Origin, multipart boundaries, Content-Length and X-DataPilot. Enforce CSRF. Set WEB_ORIGIN to the router origin without a trailing slash. Check static resources and login redirects. The unbound development identity is shared. Never expose development mode.

The API requires one client-secret XSUAA binding with identityzoneid, clientid, xsappname and HTTPS url. Validate issuer exactly against the binding URL plus /oauth/token and audience against clientid or xsappname. The SDK verifies token signatures. Confirm token signing keys, rotation, scope mapping and identity provider stability. New owners use a hash of zone, origin and subject. **Before upgrading any prior authenticated environment**, inventory legacy zone/login keys and map them to verified subjects under controlled review. Back up, rehearse a transactional update, check cross-user denial and reconcile counts. Unmapped records remain inaccessible. Never automatically associate records by reused login. Local owner local remains unchanged.

## Persistent storage and recovery

Set DATABASE_URL through a protected runtime mechanism. Use postgresql+psycopg, DNS hostname, database, percent-encoded credentials, sslmode=verify-full and a trusted CA via sslrootcert or PGSSLROOTCERT. Automatic conversion of vendor bindings is not provided. Set a dedicated schema and permissions for transactional migrations, indexes, advisory locks and CRUD. Each worker allows five pooled and three overflow connections, a ten-second pool wait, five-second connect timeout and 900-second recycle. Budget for rolling deployments and separate source connections.

Run python -m app.core.database with the same settings for a controlled preflight. Startup also upgrades to Alembic head under the PostgreSQL transaction lock. Revision 0001 adopts the original ledger, 0002 adds reports. Verify alembic_version, snapshot digests and reports after restart. Never stamp over unexpected versions. Optional source imports use a separate read-only PG_DSN and PG_TABLES mapping limited to approved views. Every analyst sees all aliases.

Only normalized snapshots and explicitly saved decision reports persist in production PostgreSQL. Temporary multipart spooling is possible. Original uploads are not archived. Browser downloads may contain AI answers. Saved reports store the note, evidence and recomputed forecast, excluding previews and AI responses. Treat both as sensitive. Set retention and deletion procedures before onboarding customers.

Enable encryption, scheduled backups and point-in-time recovery. Agree RPO and RTO, take a pre-upgrade backup and restore into a separate isolated instance. Verify schema versions, counts, sample digests, reports and access isolation. For rollback stop writes, disable AI, restore compatible data and binaries, retest permissions and reconcile changes before reopening. Automated destructive downgrades are intentionally unavailable.
