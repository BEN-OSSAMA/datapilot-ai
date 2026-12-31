import base64
import hashlib
import json
import os
import time

from fastapi import Header, HTTPException


def development():
    return os.getenv("APP_ENV", "development") == "development" and not any(
        k in os.environ
        for k in ("VCAP_APPLICATION", "VCAP_SERVICES", "CF_INSTANCE_GUID")
    )


def credentials():
    try:
        (binding,) = json.loads(os.environ["VCAP_SERVICES"])["xsuaa"]
        c = binding["credentials"]
        if not all(
            c[k]
            for k in ("clientid", "clientsecret", "xsappname", "url", "identityzoneid")
        ) or not c["url"].startswith("https://"):
            raise ValueError
        return c
    except (TypeError, KeyError, ValueError, AttributeError):
        raise HTTPException(503, "XSUAA unavailable") from None


def authorize(header, scope):
    if development():
        return "local"
    c = credentials()
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(401, "Bearer token required")
    try:
        from sap import xssec

        context = xssec.create_security_context(token, c)
        # Read additional tenant constraints only after SDK signature validation.
        claims = json.loads(base64.urlsafe_b64decode(token.split(".")[1] + "==="))
        aud = claims["aud"]
        aud = [aud] if isinstance(aud, str) else aud
        if (
            not isinstance(aud, list)
            or not {c["clientid"], c["xsappname"]}.intersection(aud)
            or claims["iss"] != c["url"].rstrip("/") + "/oauth/token"
            or type(claims["exp"]) is not int
            or claims["exp"] <= time.time()
            or context.get_zone_id() != c["identityzoneid"]
        ):
            raise ValueError
        allowed = context.check_scope(c["xsappname"] + "." + scope)
        subject = claims.get("sub")
        user = context.get_logon_name()
    except Exception:  # noqa: BLE001 - sanitize authentication failures
        raise HTTPException(401, "Token rejected") from None
    if not allowed or not user or not isinstance(subject, str) or not subject:
        raise HTTPException(403, "Required user role missing")
    key = json.dumps([c["identityzoneid"], claims.get("origin"), subject])
    return "subject:" + hashlib.sha256(key.encode()).hexdigest()


def identity(authorization: str = Header("")) -> str:
    return authorize(authorization, "Analyze")


def administrator(authorization: str = Header("")) -> str:
    return authorize(authorization, "IntegrationAdmin")
