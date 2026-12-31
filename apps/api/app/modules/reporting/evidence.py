from pydantic import BaseModel

from ..analytics.kpi import KPI, aggregate
from ..discovery.profile import Column, profile


class Source(BaseModel):
    id: str
    name: str
    created: str
    digest: str


class Evidence(Source):
    rows: int
    duplicates: int
    columns: list[Column]
    kpis: list[KPI]
    preview: list[list[str | None]]
    method: str = "All rows including duplicates. Sum, arithmetic mean, minimum and maximum exclude missing values per numeric field. Digest covers normalized split JSON."


def report(source, df):
    columns = profile(df)
    return Evidence(
        **source,
        rows=len(df),
        duplicates=df.duplicated().sum(),
        columns=columns,
        kpis=aggregate(df, columns),
        preview=df.head(25).to_numpy(dtype=object, na_value=None).tolist(),
    )
