"""Primal attack on search-LWE: Kannan embedding, LLL, then progressive BKZ."""

import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass

import numpy as np
from fpylll import BKZ, IntegerMatrix, load_strategies_json

from .instances import LweInstance
from .lattice import embedding_generators, reduced_basis
from .modular import solve_mod_prime
from .verify import Residual, residual

LLL_BLOCK_SIZE = 2  # the assignment reports plain LLL as beta = 2
BKZ_MAX_LOOPS = 8  # BKZ 2.0 style: a few tours per block size, with auto-abort


@dataclass(frozen=True)
class AttackOutcome:
    """Result of one progressive run; beta is the smallest block size that worked."""

    name: str
    m_sub: int
    d: int
    beta: int | None
    seconds: float
    residual: Residual | None

    @property
    def solved(self) -> bool:
        return self.beta is not None


def run(
    instance: LweInstance,
    m_sub: int,
    max_beta: int,
    step: int = 2,
    log: Callable[[str], None] = print,
) -> AttackOutcome:
    """Reduce one basis progressively and stop at the first block size that reveals s."""
    params = instance.params
    generators = embedding_generators(
        instance.matrix[:m_sub], instance.rhs[:m_sub], params.q, params.tau
    )
    started = time.monotonic()
    basis = reduced_basis(generators)
    strategies = load_strategies_json(BKZ.DEFAULT_STRATEGY)

    for beta in _schedule(max_beta, step):
        if beta > LLL_BLOCK_SIZE:
            BKZ.reduction(basis, _bkz_params(beta, strategies))
        found = _first_verified_secret(basis, instance, m_sub)
        elapsed = time.monotonic() - started
        status = "solved" if found is not None else "no"
        log(f"{params.name}: beta={beta:3d} d={basis.nrows} t={elapsed:8.1f}s {status}")
        if found is not None:
            return AttackOutcome(params.name, m_sub, basis.nrows, beta, elapsed, found)

    return AttackOutcome(params.name, m_sub, basis.nrows, None, time.monotonic() - started, None)


def _schedule(max_beta: int, step: int) -> Iterator[int]:
    """LLL first, then growing block sizes."""
    yield LLL_BLOCK_SIZE
    yield from range(LLL_BLOCK_SIZE + step, max_beta + 1, step)


def _bkz_params(beta: int, strategies) -> BKZ.Param:
    return BKZ.Param(
        block_size=beta,
        strategies=strategies,
        flags=BKZ.AUTO_ABORT | BKZ.GH_BND,
        max_loops=BKZ_MAX_LOOPS,
    )


def _candidate_errors(basis: IntegerMatrix, tau: int) -> Iterator[np.ndarray]:
    """Basis rows of the form (+-e | +-tau), sign-normalised so the last entry is +tau."""
    for index in range(basis.nrows):
        row = np.array(list(basis[index]), dtype=np.int64)
        if abs(row[-1]) == tau:
            yield row[:-1] * (1 if row[-1] > 0 else -1)


def _first_verified_secret(
    basis: IntegerMatrix, instance: LweInstance, m_sub: int
) -> Residual | None:
    """Turn each candidate error into a secret and check it against all m samples."""
    params = instance.params
    sub_matrix, sub_rhs = instance.matrix[:m_sub], instance.rhs[:m_sub]
    for error in _candidate_errors(basis, params.tau):
        secret = solve_mod_prime(sub_matrix, sub_rhs - error, params.q)
        if secret is None:
            continue
        check = residual(instance, secret)
        if check.accepted:
            return check
    return None
