import numpy as np
import pandas as pd
import statsmodels.api as sm
from fastapi import HTTPException
from pydantic import BaseModel, Field
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from ..discovery.profile import numeric


class Spec(BaseModel):
    date: str
    metric: str
    season: int = Field(default=7, ge=2, le=365)


class Score(BaseModel):
    model: str
    mae: float
    rmse: float
    wape_pct: float | None


class Forecast(BaseModel):
    spec: Spec
    selected: str
    validation: list[Score]
    holdout: list[Score]
    coverage: float
    radius: float
    next_date: str
    prediction: float
    lower: float
    upper: float
    dates: list[str]
    actual: list[float]
    predicted: list[float]


def predict(y, season):
    # Center time at forecast origin so intercept predicts next value.
    x = np.arange(-len(y), 0, dtype=float)
    trend = sm.OLS(y, sm.add_constant(x)).fit().params[0]
    return {"Naive": y[-1], "Seasonal naive": y[-season], "OLS trend": trend}


def scores(actual, predictions):
    denom = np.abs(actual).sum()
    return [
        Score(
            model=k,
            mae=mean_absolute_error(actual, p),
            rmse=root_mean_squared_error(actual, p),
            wape_pct=100 * np.abs(actual - p).sum() / denom if denom else None,
        )
        for k, p in predictions.items()
    ]


def forecast(df, spec, columns):
    kinds = {c.name: c.kind for c in columns}
    if (
        kinds.get(spec.date) != "date"
        or kinds.get(spec.metric) != "number"
        or len(df) < 20 + max(10, 2 * spec.season)
    ):
        raise HTTPException(
            422,
            "Choose date and numeric fields with at least 20 + max(10, twice season) rows",
        )
    try:
        index = pd.DatetimeIndex(
            pd.to_datetime(df[spec.date], format="ISO8601", utc=True)
        )
        series = pd.Series(
            numeric(df[spec.metric]).to_numpy(), index=index
        ).sort_index()
        freq = pd.infer_freq(series.index)
        if not freq or index.hasnans or series.isna().any():
            raise ValueError
        future = pd.date_range(series.index[-1], periods=2, freq=freq)[1]
    except (ValueError, TypeError, OverflowError):
        raise HTTPException(
            422, "Need unique, regularly spaced dates and complete values"
        )
    y = series.to_numpy()

    def window(start):
        steps = [predict(y[:i], spec.season) for i in range(start, start + 10)]
        return {key: np.array([p[key] for p in steps]) for key in steps[0]}

    validation = window(len(y) - 20)
    ranking = scores(y[-20:-10], validation)
    best = min(ranking, key=lambda s: s.mae).model
    radius = np.quantile(np.abs(y[-20:-10] - validation[best]), 0.8, method="higher")
    test = window(len(y) - 10)
    point = predict(y, spec.season)[best]
    return Forecast(
        spec=spec,
        selected=best,
        validation=ranking,
        holdout=scores(y[-10:], test),
        coverage=(np.abs(y[-10:] - test[best]) <= radius).mean(),
        radius=radius,
        next_date=future.isoformat(),
        prediction=point,
        lower=point - radius,
        upper=point + radius,
        dates=[d.isoformat() for d in series.index[-30:]],
        actual=y[-30:].tolist(),
        predicted=test[best].tolist(),
    )
