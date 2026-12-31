import hashlib
import json
import os
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Literal

import pandas as pd
from fastapi import APIRouter, Depends, FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .core.database import migrate, query
from .core.logging_config import log_request
from .core.security import administrator, credentials, development, identity
from .modules.ai_agent.analyst import Answer, Question, ask
from .modules.ai_agent.provider import invoke, status
from .modules.connectors.ingest import postgres, sources, upload
from .modules.forecasting.model import Forecast, Spec, forecast
from .modules.reporting.archive import Decision, archive, latest
from .modules.reporting.evidence import Evidence, Source, report


@asynccontextmanager
async def lifespan(app):
    if not development():
        credentials()
        if not origin.startswith("https://"):
            raise RuntimeError("Set HTTPS WEB_ORIGIN")
    migrate()
    yield


local_docs = development()
app = FastAPI(
    openapi_url="/openapi.json" if local_docs else None,
    title="DataPilot AI API",
    version="0.3.0",
    lifespan=lifespan,
)
origin = os.getenv("WEB_ORIGIN", "http://localhost:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "X-DataPilot"],
)
app.middleware("http")(log_request)
api = APIRouter(prefix="/api")


@app.middleware("http")
async def guard(request, call_next):
    from fastapi.responses import JSONResponse

    if request.method == "POST":
        if (
            request.headers.get("x-datapilot") != "1"
            or request.headers.get("origin", origin) != origin
        ):
            return JSONResponse({"detail": "Untrusted request"}, 403)
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or len(size) > 9 or int(size) > 4100000:
            return JSONResponse({"detail": "Missing or excessive content length"}, 413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health")
def health():
    return {"status": "ok", "application": "DataPilot AI"}


def save(owner, name, df):
    payload = df.to_json(orient="split", force_ascii=False)
    if len(payload.encode()) > 8000000:
        raise HTTPException(413, "Snapshot too large")
    source = {
        "id": str(uuid.uuid4()),
        "name": name[:150],
        "created": datetime.now(UTC).isoformat(),
        "digest": hashlib.sha256(payload.encode()).hexdigest(),
    }
    evidence = report(source, df)
    query(
        "INSERT INTO snapshots (id,owner,name,created,digest,payload) VALUES (:id,:owner,:name,:created,:digest,:payload)",
        **source,
        owner=owner,
        payload=payload,
    )
    return evidence


def load(key: str, owner: str = Depends(identity)):
    rows = query(
        "SELECT * FROM snapshots WHERE id=:key AND owner=:owner", key=key, owner=owner
    )
    if not rows:
        raise HTTPException(404, "Snapshot not found")
    source = dict(rows[0])
    df = pd.DataFrame(**json.loads(source.pop("payload")))
    return report(source, df), df


@api.get("/datasets")
def datasets(owner: str = Depends(identity)) -> list[Source]:
    return query(
        "SELECT id,name,created,digest FROM snapshots WHERE owner=:owner ORDER BY created DESC",
        owner=owner,
    )


@api.post("/datasets")
def create(file: UploadFile, owner: str = Depends(identity)) -> Evidence:
    return save(owner, file.filename or "upload", upload(file))


@api.get("/sources")
def aliases(owner: str = Depends(identity)) -> list[str]:
    return list(sources())


@api.post("/sources/{alias}")
def connect(alias: str, owner: str = Depends(identity)) -> Evidence:
    return save(owner, alias, postgres(alias))


snapshot = Depends(load)


@api.get("/datasets/{key}")
def detail(data=snapshot) -> Evidence:
    return data[0]


@api.post("/datasets/{key}/forecast")
def project(spec: Spec, data=snapshot) -> Forecast:
    evidence, df = data
    return forecast(df, spec, evidence.columns)


@api.post("/datasets/{key}/ask")
def analyst(body: Question, data=snapshot) -> Answer:
    return ask(body, *data)


class Probe(BaseModel):
    confirm: Literal["CHECK_DEPLOYMENT"]


@api.get("/integrations/ai/status", dependencies=[Depends(administrator)])
def ai_status():
    return status()


@api.post("/integrations/ai/test", dependencies=[Depends(administrator)])
def ai_test(body: Probe):
    if os.getenv("AI_ALLOW_PROBE") != "true":
        raise HTTPException(403, "Live connection checks disabled")
    return invoke()


@api.post("/datasets/{key}/reports", status_code=201)
def persist_report(body: Decision, data=snapshot):
    return archive(body, data)


@api.get("/datasets/{key}/reports/latest")
def saved_report(data=snapshot):
    return latest(data)


app.include_router(api)
