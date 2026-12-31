"""Server-only SAP configuration. Status never initializes the SDK."""

import json
import os
import re
from functools import cached_property
from urllib.parse import urlsplit

import requests
from fastapi import HTTPException


def config():
    try:
        bindings = json.loads(os.getenv("VCAP_SERVICES", "{}")).get("aicore", [])
        if bindings:
            (binding,) = bindings
            c = binding["credentials"]
            base = (
                c["serviceurls"]["AI_API_URL"].rstrip("/").removesuffix("/v2") + "/v2"
            )
            auth = c["url"]
            client, secret = c["clientid"], c["clientsecret"]
        else:
            base, auth, client, secret = [
                os.getenv("AICORE_" + key, "")
                for key in ("BASE_URL", "AUTH_URL", "CLIENT_ID", "CLIENT_SECRET")
            ]
        group = os.getenv("AICORE_RESOURCE_GROUP", "")
        model = os.getenv("AI_MODEL", "")
        if not all(
            isinstance(v, str) and v.strip()
            for v in (base, auth, client, secret, group, model)
        ):
            return None
        for url in (base, auth):
            u = urlsplit(url)
            if (
                u.scheme != "https"
                or not u.hostname
                or u.username
                or u.query
                or u.fragment
            ):
                return None
        if os.getenv("SKIP_AUTHORIZATION", "").lower() == "true":
            return None
        return {
            "base_url": base.rstrip("/"),
            "auth_url": auth.rstrip("/").removesuffix("/oauth/token") + "/oauth/token",
            "client_id": client,
            "client_secret": secret,
            "resource_group": group,
            "model": model,
        }
    except (ValueError, TypeError, KeyError, AttributeError):
        return None


def approvals():
    return {
        entry.strip()
        for entry in os.getenv("AI_APPROVED_DIGESTS", "").split(",")
        if re.fullmatch("[0-9a-f]{64}", entry.strip())
    }


def status():
    configured = bool(config())
    enabled = os.getenv("AI_CORE_ENABLED") == "true"
    return {
        "status": ("CONFIGURED" if enabled else "DISABLED")
        if configured
        else "NOT CONFIGURED",
        "inference_enabled": configured and enabled and bool(approvals()),
    }


class OAuth:
    def __init__(self, settings):
        self.settings = settings

    @cached_property
    def bearer(self):
        c = self.settings
        response = requests.post(
            c["auth_url"],
            auth=(c["client_id"], c["client_secret"]),
            data={"grant_type": "client_credentials"},
            timeout=(5, 10),
            allow_redirects=False,
        )
        if response.status_code != 200:
            raise HTTPException(
                502, "SAP OAuth denied or unavailable. Check the service binding."
            )
        return "Bearer " + response.json()["access_token"]


def invoke(messages=None):
    c = config()
    if not c:
        raise HTTPException(503, "SAP AI Core is disabled or NOT CONFIGURED")
    if messages is not None and os.getenv("AI_CORE_ENABLED") != "true":
        raise HTTPException(503, "SAP AI Core is disabled")
    from ai_core_sdk.ai_core_v2_client import AICoreV2Client
    from gen_ai_hub.proxy.gen_ai_hub_proxy.client import GenAIHubProxyClient
    from gen_ai_hub.proxy.native.openai import OpenAI
    from openai import APITimeoutError

    try:
        oauth = OAuth(c)
        bearer = oauth.bearer
        core = AICoreV2Client(
            base_url=c["base_url"],
            resource_group=c["resource_group"],
            token_creator=lambda: bearer,
            connect_timeout=5,
            read_timeout=15,
            num_request_retries=1,
        )
        proxy = GenAIHubProxyClient(ai_core_client=core)
        selection = {"model_name": c["model"]}
        if os.getenv("AI_DEPLOYMENT_ID"):
            selection["deployment_id"] = os.environ["AI_DEPLOYMENT_ID"]
        if messages is None:
            if not proxy.select_deployment(**selection):
                raise HTTPException(502, "No matching SAP deployment")
            return {"status": "CONNECTED", "inference": False}
        with OpenAI(proxy_client=proxy, timeout=30, max_retries=0) as client:
            response = client.chat.completions.create(
                **selection,
                messages=messages,
                response_format={"type": "json_object"},
                max_completion_tokens=120,
            )
            return response.choices[0].message.content
    except HTTPException:
        raise
    except (requests.Timeout, APITimeoutError, TimeoutError):
        raise HTTPException(504, "SAP AI Core timed out") from None
    except Exception as exc:  # noqa: BLE001 - prevent provider payload disclosure
        code = getattr(exc, "status_code", None)
        if code in (401, 403):
            raise HTTPException(
                502, "SAP access denied. Check resource group and roles."
            ) from None
        raise HTTPException(
            502, "SAP AI Core request failed. Check deployment and model compatibility."
        ) from None
