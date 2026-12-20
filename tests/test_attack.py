"""End-to-end smoke test of the attack on a small instance that LLL already solves."""

from lwebonus.attack import run
from lwebonus.instances import generate
from lwebonus.params import SEED, LweParams

SMALL = LweParams("T0", n=20, alpha=0.020)  # q = 401, sigma ~ 3.2, tau = 3


def test_attack_recovers_the_secret_on_a_small_instance():
    instance = generate(SMALL, SEED)
    outcome = run(instance, m_sub=60, max_beta=20, log=lambda _: None)

    assert outcome.beta is not None
    assert outcome.d == 61
    assert outcome.residual.matches_planted_secret
    assert outcome.residual.accepted
