"""Empirical model predicting the BKZ block size from the instance parameters."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import log

import numpy as np

from .params import LweParams


def hardness(params: LweParams) -> float:
    """n / ln(q/sigma), the usual scale-free measure of how hard an LWE instance is."""
    return params.n / log(params.q / params.sigma)


@dataclass(frozen=True)
class BetaModel:
    """beta = slope * n/ln(q/sigma) + intercept, fitted by least squares on I1-I5."""

    slope: float
    intercept: float

    def predict(self, params: LweParams) -> float:
        return self.slope * hardness(params) + self.intercept

    def as_dict(self) -> dict:
        return {"slope": round(self.slope, 4), "intercept": round(self.intercept, 4)}


def fit(samples: Sequence[tuple[LweParams, int]]) -> BetaModel:
    """Fit on (parameters, observed beta) pairs."""
    x = np.array([hardness(params) for params, _ in samples])
    y = np.array([beta for _, beta in samples], dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    return BetaModel(slope=float(slope), intercept=float(intercept))
