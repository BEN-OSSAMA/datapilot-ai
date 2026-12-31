import json
import uuid
from datetime import UTC, datetime

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ...core.database import query
from ..forecasting.model import Spec, forecast


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(max_length=4000)
    spec: Spec | None = None


def archive(body, data):
    evidence, df = data
    projection = forecast(df, body.spec, evidence.columns) if body.spec else None
    record = {
        "id": str(uuid.uuid4()),
        "generated": datetime.now(UTC).isoformat(),
        "decision": body.decision,
        "evidence": evidence.model_dump(exclude={"preview"}),
        "forecast": projection.model_dump() if projection else None,
    }
    query(
        "INSERT INTO reports (id,snapshot_id,created,payload) VALUES (:id,:snapshot,:created,:payload)",
        id=record["id"],
        snapshot=evidence.id,
        created=record["generated"],
        payload=json.dumps(record, allow_nan=False),
    )
    return {"id": record["id"], "generated": record["generated"]}


def latest(data):
    rows = query(
        "SELECT payload FROM reports WHERE snapshot_id=:key ORDER BY created DESC,id DESC LIMIT 1",
        key=data[0].id,
    )
    if not rows:
        raise HTTPException(404, "No saved report for this snapshot")
    return json.loads(rows[0]["payload"])
