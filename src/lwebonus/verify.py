"""Verification of a recovered secret against all m samples."""

from dataclasses import dataclass
from math import sqrt

import numpy as np

from .instances import LweInstance
from .modular import center

# A correct secret leaves the planted error, whose norm sits close to sigma*sqrt(m);
# a wrong one leaves a uniform residual with norm about q*sqrt(m/12).
ACCEPT_FACTOR = 1.1


@dataclass(frozen=True)
class Residual:
    """Centered residual e = (b - A s) mod+- q, measured on all m samples."""

    l2: float
    linf: int
    sigma_sqrt_m: float
    accepted: bool
    matches_planted_secret: bool


def residual(instance: LweInstance, candidate: np.ndarray) -> Residual:
    """Measure the residual left by a candidate secret on every sample."""
    params = instance.params
    error = center(instance.rhs - instance.matrix @ candidate, params.q)
    l2 = float(np.linalg.norm(error))
    sigma_sqrt_m = params.sigma * sqrt(params.m)
    return Residual(
        l2=l2,
        linf=int(np.abs(error).max()),
        sigma_sqrt_m=sigma_sqrt_m,
        accepted=l2 <= ACCEPT_FACTOR * sigma_sqrt_m,
        matches_planted_secret=bool(np.array_equal(candidate % params.q, instance.secret)),
    )
