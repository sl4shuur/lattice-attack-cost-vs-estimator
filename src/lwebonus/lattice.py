"""Kannan embedding of search-LWE into uSVP."""

import numpy as np
from fpylll import LLL, IntegerMatrix


def embedding_generators(matrix: np.ndarray, rhs: np.ndarray, q: int, tau: int) -> np.ndarray:
    """Generators of the embedding lattice, which has dimension m_sub + 1.

    The n + m_sub + 1 rows are the n columns of A, the vectors q*Z^m_sub, and
    (b | tau); the first n are redundant and LLL removes them. The target vector
    is (e | tau) with e = b - A s mod+- q, of norm ~ sqrt(sigma^2*m_sub + tau^2).
    Embedding technique: Kannan, Math. of Operations Research 12(3), 1987.
    """
    m_sub, n = matrix.shape
    zero_column = np.zeros((n, 1), dtype=np.int64)
    lwe_block = np.hstack([matrix.T, zero_column])
    q_block = np.hstack([q * np.eye(m_sub, dtype=np.int64), np.zeros((m_sub, 1), np.int64)])
    target_block = np.append(rhs, tau).reshape(1, m_sub + 1)
    return np.vstack([lwe_block, q_block, target_block])


def reduced_basis(generators: np.ndarray) -> IntegerMatrix:
    """LLL-reduce a generating set and drop the zero rows that fplll moves to the top."""
    basis = IntegerMatrix.from_matrix(generators.tolist())
    LLL.reduction(basis)
    first_nonzero = next(i for i in range(basis.nrows) if any(basis[i]))
    return basis.submatrix(first_nonzero, 0, basis.nrows, basis.ncols)
