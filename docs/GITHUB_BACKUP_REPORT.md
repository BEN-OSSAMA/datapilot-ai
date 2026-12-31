# Phase 3 backup verification

Local baseline only. GitHub backup remains unverified.

- Origin is https://github.com/BEN-OSSAMA/datapilot-ai.git for fetch and push.
- Branch `main` began with no local history or index entries.
- Baseline commit `3701ca8b64a29b6f92fa785ef2b07d7a8ecce5c0` contains 79 files. This report follows in a separate commit.
- Private visibility is expected but unverified. GitHub CLI was unavailable and HTTPS Git authentication failed before remote references could be read.
- The user authorized the first normal push to origin/main on 2026-12-31, conditional on private visibility, remote history, tag and security checks. No push attempted. The configured credential helper could not run basctl. Anonymous API access returned HTTP 404, which cannot establish visibility. Remote commit comparison is pending. Annotated tag `v0.3.0-phase3` has not been created locally. Remote tag status is unknown.

## Scope and security

The baseline contains the API, forecasting, AI integrations, migrations, frontend, tests, documentation, scripts, CI, Cloud Foundry manifests, router and XSUAA configuration, MTA descriptor, requirements, npm manifest and lockfile, blank credential template and synthetic orders sample. Run `git ls-tree -r --name-only 3701ca8` for the inventory.

Excluded local credentials, environment overrides, service exports, certificates, uploads, customer datasets and reports, databases, dependency directories, caches, build outputs and archives. Restore secrets separately through approved service bindings.

Local filename and pattern checks covered all 79 candidate files and staged blobs. No embedded secrets identified. Matches reviewed included runtime references, generated test values and an archive digest. Gitleaks, TruffleHog and detect-secrets were unavailable. There were no earlier local commits to scan. Remote history remains unchecked. Local git fsck passed. A repeat scan of the 80 indexed files at f740cdf9b7c597f8bb9cc028e0277bd4b67f94be found no additional issues. Report matches were Git hashes.

## Checks executed

All passed using installed dependencies. Backend ran in a temporary project copy to isolate the local database.

- API `env -u OPENSSL_CONF -u OPENSSL_MODULES python -m pytest -q` passed 24 tests with 18 warnings.
- API `ruff check app migrations tests` passed.
- Web `node --test tests/*.test.mjs` passed 2 tests.
- Web `npm run lint`, `npm run build` and `node_modules/.bin/tsc --noEmit` passed.

## Restore after remote verification

Authenticate with GitHub using an account authorized for the private repository. After publication, clone and verify the tag against the baseline before installing dependencies.

```bash
git clone --branch main https://github.com/BEN-OSSAMA/datapilot-ai.git
cd datapilot-ai
git fsck --full
git merge-base --is-ancestor 3701ca8b64a29b6f92fa785ef2b07d7a8ecce5c0 'v0.3.0-phase3^{commit}' || exit 1
git switch --detach v0.3.0-phase3
(cd apps/api && python3.13 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt)
(cd apps/web && npm ci)
```

Follow README.md for local startup and synthetic checks. For deployment follow docs/CLOUD_FOUNDRY_DEPLOYMENT_GUIDE.md and provision fresh bindings. Local database contents and uploaded data require separate recovery.
