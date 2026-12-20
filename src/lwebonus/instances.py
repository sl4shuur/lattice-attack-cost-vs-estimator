"""Deterministic generation of the six search-LWE instances."""

from dataclasses import dataclass

import numpy as np

from .params import LweParams


@dataclass(frozen=True)
class LweInstance:
    """A search-LWE instance: uniform A and s, rounded Gaussian e, b = (A s + e) mod q."""

    params: LweParams
    matrix: np.ndarray  # A, shape (m, n)
    secret: np.ndarray  # s, shape (n,)
    rhs: np.ndarray  # b, shape (m,)


def generate(params: LweParams, seed: int) -> LweInstance:
    """Build one instance; the draw depends only on (seed, n, alpha), so runs are reproducible."""
    rng = np.random.default_rng([seed, params.n, round(params.alpha * 1000)])
    q, m, n = params.q, params.m, params.n

    matrix = rng.integers(0, q, size=(m, n), dtype=np.int64)
    secret = rng.integers(0, q, size=n, dtype=np.int64)
    error = np.rint(rng.normal(0.0, params.sigma, size=m)).astype(np.int64)
    rhs = (matrix @ secret + error) % q

    return LweInstance(params=params, matrix=matrix, secret=secret, rhs=rhs)
