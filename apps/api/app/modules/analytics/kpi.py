from pydantic import BaseModel

from ..discovery.profile import numeric


class KPI(BaseModel):
    column: str
    count: int
    total: float
    mean: float
    minimum: float
    maximum: float


def aggregate(df, columns):
    result = []
    for col in columns:
        if col.kind == "number":
            s = numeric(df[col.name]).dropna()
            result.append(
                KPI(
                    column=col.name,
                    count=len(s),
                    total=s.sum(),
                    mean=s.mean(),
                    minimum=s.min(),
                    maximum=s.max(),
                )
            )
    return result
