"""Small modular-arithmetic helpers over the prime field Z_q."""

import numpy as np


def center(values: np.ndarray, q: int) -> np.ndarray:
    """Centered representative mod+- q, i.e. the lift into (-q/2, q/2]."""
    return ((values + q // 2) % q) - q // 2


def solve_mod_prime(matrix: np.ndarray, rhs: np.ndarray, q: int) -> np.ndarray | None:
    """Solve `matrix @ x = rhs (mod q)` for prime q, or return None if inconsistent.

    Plain Gauss-Jordan elimination; the system is over-determined (rows >= columns),
    so the remaining rows are checked for consistency at the end.
    """
    rows, cols = matrix.shape
    work = np.concatenate([matrix % q, (rhs % q).reshape(rows, 1)], axis=1)
    pivot_rows: list[int] = []

    for col in range(cols):
        pivot = _find_pivot(work, col, len(pivot_rows))
        if pivot is None:
            return None  # rank < cols: secret is not determined
        row = len(pivot_rows)
        work[[row, pivot]] = work[[pivot, row]]
        work[row] = (work[row] * pow(int(work[row, col]), -1, q)) % q
        _eliminate_column(work, row, col, q)
        pivot_rows.append(row)

    solution = work[: len(pivot_rows), cols] % q
    if np.any(work[len(pivot_rows) :, cols] % q):
        return None  # inconsistent in the unused rows
    return solution


def _find_pivot(work: np.ndarray, col: int, start_row: int) -> int | None:
    nonzero = np.nonzero(work[start_row:, col])[0]
    return None if nonzero.size == 0 else start_row + int(nonzero[0])


def _eliminate_column(work: np.ndarray, pivot_row: int, col: int, q: int) -> None:
    factors = work[:, col].copy()
    factors[pivot_row] = 0
    work -= np.outer(factors, work[pivot_row])
    work %= q
