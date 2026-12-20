"""Small modular-arithmetic helpers over the prime field Z_q."""

import numpy as np


def center(values: np.ndarray, q: int) -> np.ndarray:
    """Centered representative mod+- q, i.e. the lift into (-q/2, q/2]."""
    return ((values + q // 2) % q) - q // 2


def solve_mod_prime(matrix: np.ndarray, rhs: np.ndarray, q: int) -> np.ndarray | None:
    """Solve `matrix @ x = rhs (mod q)` for prime q, or return None if there is no solution.

    Gauss-Jordan elimination. The system is over-determined, so after eliminating
    the first `cols` rows the remaining ones are checked for consistency.
    """
    rows, cols = matrix.shape
    work = np.concatenate([matrix % q, (rhs % q).reshape(rows, 1)], axis=1)

    for col in range(cols):
        pivot = _find_pivot(work, col)
        if pivot is None:
            return None  # rank below cols: the solution is not determined
        work[[col, pivot]] = work[[pivot, col]]
        work[col] = (work[col] * pow(int(work[col, col]), -1, q)) % q
        _eliminate_column(work, col, q)

    if work[cols:, cols].any():
        return None  # the unused rows contradict the solution
    return work[:cols, cols].copy()


def _find_pivot(work: np.ndarray, col: int) -> int | None:
    nonzero = np.nonzero(work[col:, col])[0]
    return None if nonzero.size == 0 else col + int(nonzero[0])


def _eliminate_column(work: np.ndarray, col: int, q: int) -> None:
    factors = work[:, col].copy()
    factors[col] = 0
    work -= np.outer(factors, work[col])
    work %= q
