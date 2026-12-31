import numpy as np
import pandas as pd
from pydantic import BaseModel


class Column(BaseModel):
    name: str
    kind: str
    missing: int
    distinct: int


def numeric(s):
    return pd.to_numeric(s, errors="coerce").astype(float)


def profile(df):
    result = []
    for name, s in df.items():
        valid = s.dropna()
        kind = "text"
        if len(valid):
            values = numeric(valid)
            if np.isfinite(values).all() and (values.abs() <= 1e15).all():
                kind = "number"
            elif (
                pd.to_datetime(valid, format="ISO8601", errors="coerce", utc=True)
                .notna()
                .all()
            ):
                kind = "date"
        result.append(
            Column(name=name, kind=kind, missing=s.isna().sum(), distinct=s.nunique())
        )
    return result
