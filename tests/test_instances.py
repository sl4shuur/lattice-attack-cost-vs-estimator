import numpy as np

from lwebonus.instances import generate
from lwebonus.params import BY_NAME, SEED
from lwebonus.verify import residual


def test_generation_is_reproducible():
    params = BY_NAME["I1"]
    first, second = generate(params, SEED), generate(params, SEED)
    assert np.array_equal(first.matrix, second.matrix)
    assert np.array_equal(first.secret, second.secret)
    assert np.array_equal(first.rhs, second.rhs)


def test_planted_secret_verifies_and_a_wrong_one_does_not():
    instance = generate(BY_NAME["I1"], SEED)
    good = residual(instance, instance.secret)
    assert good.accepted and good.matches_planted_secret
    # Error norm should sit within a few percent of sigma*sqrt(m).
    assert 0.9 < good.l2 / good.sigma_sqrt_m < 1.1

    wrong = instance.secret.copy()
    wrong[0] = (wrong[0] + 1) % instance.params.q
    assert not residual(instance, wrong).accepted


def test_shapes_follow_the_convention():
    instance = generate(BY_NAME["I3"], SEED)
    params = instance.params
    assert instance.matrix.shape == (params.m, params.n)
    assert instance.rhs.shape == (params.m,)
    assert instance.matrix.max() < params.q
