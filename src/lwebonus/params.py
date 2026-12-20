"""LWE parameter sets, following the TU Darmstadt LWE Challenge convention."""

from dataclasses import dataclass
from math import pi, sqrt

# Personal seed for instance generation (last four digits of the student ID).
SEED = 4729


def next_prime(lower: int) -> int:
    """Smallest prime strictly greater than `lower` (inputs here are tiny)."""
    candidate = lower + 1
    while not _is_prime(candidate):
        candidate += 1
    return candidate


def _is_prime(value: int) -> bool:
    if value < 2:
        return False
    for divisor in range(2, int(sqrt(value)) + 1):
        if value % divisor == 0:
            return False
    return True


@dataclass(frozen=True)
class LweParams:
    """One LWE Challenge style instance: q = next_prime(n^2), m = n^2, sigma = alpha*q/sqrt(2*pi)."""

    name: str
    n: int
    alpha: float

    @property
    def q(self) -> int:
        return next_prime(self.n**2)

    @property
    def m(self) -> int:
        return self.n**2

    @property
    def sigma(self) -> float:
        return self.alpha * self.q / sqrt(2 * pi)

    @property
    def tau(self) -> int:
        """Kannan embedding factor, fixed by the assignment to round(sigma)."""
        return round(self.sigma)


CALIBRATION = (
    LweParams("I1", n=40, alpha=0.010),
    LweParams("I2", n=40, alpha=0.015),
    LweParams("I3", n=45, alpha=0.012),
    LweParams("I4", n=50, alpha=0.010),
    LweParams("I5", n=60, alpha=0.005),
)
HOLDOUT = LweParams("I6", n=65, alpha=0.005)
ALL_PARAMS = (*CALIBRATION, HOLDOUT)

BY_NAME = {p.name: p for p in ALL_PARAMS}
