"""End-to-end smoke tests of the attack on small, fast instances."""

from lwebonus.attack import LLL_BLOCK_SIZE, run
from lwebonus.instances import generate
from lwebonus.params import SEED, LweParams

LLL_IS_ENOUGH = LweParams("T0", n=20, alpha=0.020)  # q = 401, sigma ~ 3.2, tau = 3
NEEDS_BKZ = LweParams("T0", n=25, alpha=0.020)  # q = 631, sigma ~ 5.0, tau = 5


def test_lll_alone_recovers_the_secret():
    instance = generate(LLL_IS_ENOUGH, SEED)
    outcome = run(instance, m_sub=60, max_beta=20, log=lambda _: None)

    assert outcome.beta == LLL_BLOCK_SIZE
    assert outcome.d == 61
    assert outcome.residual.matches_planted_secret
    assert outcome.residual.accepted


def test_progressive_bkz_recovers_a_secret_that_lll_misses():
    """Fewer samples, so the first block sizes run before the secret appears."""
    instance = generate(NEEDS_BKZ, SEED)
    outcome = run(instance, m_sub=50, max_beta=30, log=lambda _: None)

    assert outcome.beta is not None
    assert outcome.beta > LLL_BLOCK_SIZE
    assert outcome.residual.matches_planted_secret
    assert outcome.residual.accepted
