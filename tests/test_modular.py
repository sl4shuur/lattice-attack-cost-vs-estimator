import numpy as np
import pytest

from lwebonus.modular import center, solve_mod_prime


def test_center_maps_into_symmetric_range():
    q = 1601
    values = np.array([0, 1, 800, 801, 1600])
    assert list(center(values, q)) == [0, 1, 800, -800, -1]


def test_solve_recovers_a_random_secret():
    q = 1601
    rng = np.random.default_rng(0)
    matrix = rng.integers(0, q, size=(60, 20))
    secret = rng.integers(0, q, size=20)
    rhs = (matrix @ secret) % q
    assert list(solve_mod_prime(matrix, rhs, q)) == list(secret)


def test_solve_returns_none_on_inconsistent_system():
    q = 1601
    rng = np.random.default_rng(1)
    matrix = rng.integers(0, q, size=(60, 20))
    rhs = (matrix @ rng.integers(0, q, size=20)) % q
    rhs[0] = (rhs[0] + 1) % q
    assert solve_mod_prime(matrix, rhs, q) is None


@pytest.mark.parametrize("seed", range(5))
def test_solve_handles_zero_pivots(seed):
    q = 101
    rng = np.random.default_rng(seed)
    matrix = rng.integers(0, q, size=(30, 10))
    matrix[0, 0] = 0
    secret = rng.integers(0, q, size=10)
    rhs = (matrix @ secret) % q
    assert list(solve_mod_prime(matrix, rhs, q)) == list(secret)
