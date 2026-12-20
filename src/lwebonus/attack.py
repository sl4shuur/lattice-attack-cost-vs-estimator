"""Primal attack on search-LWE: Kannan embedding, LLL, then progressive BKZ."""

import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from math import sqrt

import numpy as np
from fpylll import BKZ, IntegerMatrix, load_strategies_json

from .instances import LweInstance
from .lattice import embedding_generators, reduced_basis
from .modular import solve_mod_prime
from .params import LweParams
from .verify import Residual, residual

LLL_BLOCK_SIZE = 2  # the assignment reports plain LLL as beta = 2
BKZ_MAX_LOOPS = 8  # BKZ 2.0 style: a few tours per block size, with auto-abort
# Rows longer than this cannot be (e | tau), so they are not worth a linear solve.
# The margin is generous because ||e|| over only m_sub samples still varies by a few percent.
CANDIDATE_FACTOR = 1.5
M_SUB_MULTIPLE = 3  # m_sub = 3n: as good as 4n in the sweep and twice as fast
MAX_BETA = 60  # cap for one run


@dataclass(frozen=True)
class AttackOutcome:
    """Result of one progressive run; beta is the smallest block size that worked."""

    name: str
    m_sub: int
    beta: int | None
    seconds: float
    residual: Residual | None

    @property
    def d(self) -> int:
        """Dimension of the embedding lattice."""
        return self.m_sub + 1


def run(
    instance: LweInstance,
    m_sub: int,
    max_beta: int,
    step: int = 1,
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
    max_norm = CANDIDATE_FACTOR * params.sigma * sqrt(m_sub)

    for beta in _schedule(max_beta, step):
        if beta > LLL_BLOCK_SIZE:
            BKZ.reduction(basis, _bkz_params(beta, strategies))
        found = _first_accepted_residual(basis, instance, m_sub, max_norm)
        elapsed = time.monotonic() - started
        status = "solved" if found is not None else "no"
        log(f"{params.name}: beta={beta:3d} d={basis.nrows} t={elapsed:8.1f}s {status}")
        if found is not None:
            return AttackOutcome(params.name, m_sub, beta, elapsed, found)

    return AttackOutcome(params.name, m_sub, None, time.monotonic() - started, None)


def as_record(outcome: AttackOutcome, params: LweParams, seed: int) -> dict:
    """Flat JSON record of one run, including the instance it was run on."""
    return {
        "name": outcome.name,
        "seed": seed,
        "n": params.n,
        "alpha": params.alpha,
        "q": params.q,
        "m": params.m,
        "sigma": round(params.sigma, 4),
        "tau": params.tau,
        "m_sub": outcome.m_sub,
        "d": outcome.d,
        "beta": outcome.beta,
        "seconds": round(outcome.seconds, 2),
        "residual": vars(outcome.residual) if outcome.residual else None,
    }


def _schedule(max_beta: int, step: int) -> Iterator[int]:
    """LLL first, then growing block sizes."""
    yield LLL_BLOCK_SIZE
    yield from range(LLL_BLOCK_SIZE + step, max_beta + 1, step)


def _bkz_params(beta: int, strategies: list) -> BKZ.Param:
    return BKZ.Param(
        block_size=beta,
        strategies=strategies,
        flags=BKZ.AUTO_ABORT | BKZ.GH_BND,
        max_loops=BKZ_MAX_LOOPS,
    )


def _candidate_errors(basis: IntegerMatrix, tau: int, max_norm: float) -> Iterator[np.ndarray]:
    """Short basis rows of the form (+-e | +-tau), sign-normalised to last entry +tau."""
    for index in range(basis.nrows):
        row = np.array(list(basis[index]), dtype=np.int64)
        if abs(row[-1]) != tau:
            continue
        error = row[:-1] * (1 if row[-1] > 0 else -1)
        if np.linalg.norm(error) <= max_norm:
            yield error


def _first_accepted_residual(
    basis: IntegerMatrix, instance: LweInstance, m_sub: int, max_norm: float
) -> Residual | None:
    """Turn each candidate error into a secret and check it against all m samples."""
    params = instance.params
    sub_matrix, sub_rhs = instance.matrix[:m_sub], instance.rhs[:m_sub]
    for error in _candidate_errors(basis, params.tau, max_norm):
        secret = solve_mod_prime(sub_matrix, sub_rhs - error, params.q)
        if secret is None:
            continue
        check = residual(instance, secret)
        if check.accepted:
            return check
    return None
