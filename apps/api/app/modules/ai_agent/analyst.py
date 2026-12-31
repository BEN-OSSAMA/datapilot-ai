import json
import os
from typing import Literal

import numpy as np
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..forecasting.model import Spec, forecast
from .provider import approvals, invoke, status


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=1, max_length=1000)
    spec: Spec | None = None


class Answer(BaseModel):
    answer: str
    model: str
    digest: str


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    fact: int = Field(ge=0)
    action: Literal["quality", "compare", "monitor"]


ACTIONS = {
    "quality": "Check missing values and units before acting.",
    "compare": "Compare with an independently reviewed reporting period.",
    "monitor": "Monitor subsequent observations before changing plans.",
}


def ask(body, evidence, df):
    if not status()["inference_enabled"]:
        raise HTTPException(
            503, "SAP AI Core is disabled or NOT CONFIGURED for approved inference"
        )
    if evidence.digest not in approvals():
        raise HTTPException(403, "Snapshot has no AI approval")
    q = body.question.casefold()
    intent = next(
        (
            term
            for term in (
                "forecast",
                "trend",
                "anomal",
                "total",
                "average",
                "mean",
                "maximum",
                "minimum",
                "count",
                "action",
                "summary",
            )
            if term in q
        ),
        None,
    )
    if not intent:
        raise HTTPException(
            422,
            "Ask about a total, average, count, range of extrema, forecast, trend, anomaly, summary or action.",
        )
    facts = []
    labels = []
    matches = [k for k in evidence.kpis if k.column.casefold() in q]
    if intent in {"forecast", "trend", "anomal"}:
        if not body.spec:
            raise HTTPException(422, "Run a backtest for the measure first")
        f = forecast(df, body.spec, evidence.columns)
        labels.append(f.spec.metric)
        if intent == "forecast":
            facts.append(
                f"{f.selected} next estimate {f.prediction}, historical error range [{f.lower}, {f.upper}]. Holdout hits {round(10 * f.coverage)}/10. Ten checks cannot guarantee future coverage."
            )
        elif intent == "trend":
            facts.append(
                f"Last 30 observations, first to last change {f.actual[-1] - f.actual[0]}. This describes endpoints only."
            )
        else:
            q1, q3 = np.quantile(f.actual, [0.25, 0.75])
            margin = 1.5 * (q3 - q1)
            n = sum(bool(x < q1 - margin or x > q3 + margin) for x in f.actual)
            facts.append(
                f"Last 30 observations contain {n} potential outliers by the 1.5 IQR rule. Causes are unknown."
            )
    else:
        for k in matches or evidence.kpis:
            labels.append(k.column)
            facts.append(
                f"Sum {k.total}, mean {k.mean}, minimum {k.minimum}, maximum {k.maximum} across {k.count} nonmissing values. Duplicates included."
            )
    if not facts:
        raise HTTPException(422, "No numeric measures available")
    messages = [
        {
            "role": "system",
            "content": 'Select one zero-based fact index and one review action. Return JSON only with keys "fact" (integer) and "action" (quality, compare or monitor). Never generate calculations or prose.',
        },
        {"role": "user", "content": json.dumps({"intent": intent, "facts": facts})},
    ]
    raw = invoke(messages)
    try:
        choice = Selection.model_validate_json(raw)
        fact = facts[choice.fact]
    except (ValidationError, IndexError, TypeError, ValueError):
        raise HTTPException(502, "Unsupported SAP model output") from None
    return Answer(
        answer=f"Calculated · {json.dumps(labels[choice.fact], ensure_ascii=False)} · {fact}\nAI-selected suggestion · {ACTIONS[choice.action]}",
        model=os.environ["AI_MODEL"],
        digest=evidence.digest,
    )
