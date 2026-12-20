"""Verification of a recovered secret against all m samples."""

from dataclasses import asdict, dataclass
from math import sqrt

import numpy as np

from .instances import LweInstance
from .modular import center

# A correct secret leaves the planted error, whose norm concentrates at sigma*sqrt(m);
# a wrong one leaves a uniform residual with norm about q*sqrt(m/12).
ACCEPT_FACTOR = 1.1


@dataclass(frozen=True)
class Residual:
    """Centered residual e = (b - A s) mod+- q, measured on all m samples."""

    l2: float
    linf: int
    sigma_sqrt_m: float
    matches_planted_secret: bool

    @property
    def accepted(self) -> bool:
        return self.l2 <= ACCEPT_FACTOR * self.sigma_sqrt_m

    def as_dict(self) -> dict:
        return {**asdict(self), "accepted": self.accepted}


def residual(instance: LweInstance, candidate: np.ndarray) -> Residual:
    params = instance.params
    error = center(instance.rhs - instance.matrix @ candidate, params.q)
    return Residual(
        l2=float(np.linalg.norm(error)),
        linf=int(np.abs(error).max()),
        sigma_sqrt_m=params.sigma * sqrt(params.m),
        matches_planted_secret=bool(np.array_equal(candidate % params.q, instance.secret)),
    )
