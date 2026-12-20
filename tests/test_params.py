"""The parameter table must reproduce the q and sigma values printed in the assignment."""

import pytest

from lwebonus.params import ALL_PARAMS, BY_NAME, next_prime

EXPECTED = {
    "I1": (1601, 6.39),
    "I2": (1601, 9.58),
    "I3": (2027, 9.70),
    "I4": (2503, 9.99),
    "I5": (3607, 7.19),
    "I6": (4229, 8.44),
}


@pytest.mark.parametrize(("name", "expected"), EXPECTED.items())
def test_q_and_sigma_match_assignment(name, expected):
    params = BY_NAME[name]
    expected_q, expected_sigma = expected
    assert params.q == expected_q
    assert params.sigma == pytest.approx(expected_sigma, abs=0.005)


def test_q_is_next_prime_of_n_squared():
    for params in ALL_PARAMS:
        assert params.q == next_prime(params.n**2)
        assert params.m == params.n**2
