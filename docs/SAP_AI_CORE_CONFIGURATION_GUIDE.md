# SAP AI Core and Generative AI Hub configuration

**Observed status — NOT CONFIGURED.** Configuration, connectivity and inference have separate acceptance criteria. No live request has been authorized. Use [the ordered checklist](MANUAL_ACTIONS_CHECKLIST.md) for permissions and cockpit paths.

## Supported adapter

The implementation follows the [SAP Cloud SDK for AI Python documentation](https://help.sap.com/doc/generative-ai-hub-sdk/CLOUD/en-US/_reference/README_sphynx.html) and [SAP SDK repository](https://github.com/SAP/ai-sdk-python). The public guide inspected was from the 7.2 series. Installed 7.6.0 source and method signatures were used for the native OpenAI-compatible chat interface, GenAIHubProxyClient selection and AICoreV2Client injection. Select an approved Generative AI Hub deployment supporting JSON object output and max_completion_tokens. The native adapter does not invoke Orchestration V2. If policy requires orchestration filtering, masking or templates, keep AI disabled until that separate endpoint and controls are implemented and accepted.

## Server configuration

| Setting | Required value or behavior |
|---|---|
| VCAP_SERVICES | Prefer exactly one aicore entry on the API. Read credentials.url, clientid, clientsecret and serviceurls.AI_API_URL. Normalize the API root to /v2. An ambiguous binding fails closed |
| AICORE_AUTH_URL, AICORE_BASE_URL | Without a binding, inject the HTTPS OAuth issuer or token URL and versioned HTTPS API base ending in /v2 |
| AICORE_CLIENT_ID, AICORE_CLIENT_SECRET | Inject only through protected server configuration when using the fallback. No browser variables, repository secrets or pasted service keys |
| AICORE_RESOURCE_GROUP | Exact authorized resource group for discovery and inference |
| AI_MODEL, AI_DEPLOYMENT_ID | Approved model name and optional matching deployment identifier. Pin the ID where several deployments match |
| AI_ALLOW_PROBE | Default false. Enable temporarily only with approval to query live deployment metadata |
| AI_CORE_ENABLED | Default false. Set true only with separate inference and spend authorization |
| AI_APPROVED_DIGESTS | Comma-separated lowercase 64-character normalized snapshot digests. Leave empty to block inference. Review every field and all aggregates before allowing a digest. Identical normalized content shares approval across owners |

Do not set SKIP_AUTHORIZATION. Restrict changes to trusted operators and allowlist egress. Rotate credentials through the platform and restart the API. This adapter expects client-secret OAuth credentials. Certificates for AI OAuth are outside this implementation.

## Operator checks

1. With IntegrationAdmin, call GET /api/integrations/ai/status. This is local configuration inspection only. NOT CONFIGURED means incomplete or rejected settings. DISABLED means credentials are configured with inference switched off. CONFIGURED still requires inference_enabled and an approved dataset. None establishes connectivity.
2. **Only after live probe approval**, enable AI_ALLOW_PROBE and keep inference off. Through the router fetch a CSRF token using the status GET, then submit POST /api/integrations/ai/test with the same session, X-CSRF-Token, X-DataPilot set to 1, JSON content type and body `{"confirm":"CHECK_DEPLOYMENT"}`. The backend performs OAuth and deployment selection only. Require CONNECTED and inference false. Disable the probe again. No scheduled probes or automatic inference occur.
3. **Only after separate inference approval**, import reviewed synthetic data, approve its exact digest and enable inference. As Analyst ask for a total in the AI analyst tab. For trend, anomaly or forecast questions first run a backtest. The equivalent POST /api/datasets/{id}/ask accepts question and optional spec with date, metric and season. Verify model, digest and every figure against the source. Disable AI and clear approvals after acceptance.

The question is classified locally using English keywords. Only a fixed intent and calculated facts leave the API. No raw question, raw rows, field names, notes, owner identifiers or digest are in the model prompt. A forecast request recomputes the mathematical result. Trend means endpoint change over 30 observations. Anomalies count observations beyond 1.5 interquartile ranges below Q1 or above Q3 in that window. These are review flags. The only model choices accepted are an in-range fact index and one action enum. The server renders exact values and fixed suggestion text. No generated SQL, code, figures or open prose are executed or trusted.

OAuth uses a 5-second connect and 10-second read timeout with redirects disabled. Metadata calls have 5/15-second timeouts and one SDK retry. Chat uses a 30-second timeout and no automatic retry to avoid duplicate charges. These are per-request limits. Check 401 for session failures, 403 for role or approval denial, 422 for unsupported input, 503 for missing settings or gates, 502 for provider denial, incompatible deployments or invalid output, and 504 for recognized timeouts. Never paste authorization headers or full provider traces into support tickets.
