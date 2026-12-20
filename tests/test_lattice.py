"""Structural checks on the Kannan embedding lattice."""

from math import log

import pytest
from fpylll import GSO

from lwebonus.instances import generate
from lwebonus.lattice import embedding_generators, reduced_basis
from lwebonus.params import SEED, LweParams

SMALL = LweParams("T0", n=20, alpha=0.020)  # q = 401, tau = 3
M_SUB = 60


@pytest.fixture
def basis():
    instance = generate(SMALL, SEED)
    params = instance.params
    generators = embedding_generators(
        instance.matrix[:M_SUB], instance.rhs[:M_SUB], params.q, params.tau
    )
    return reduced_basis(generators)


def test_basis_has_the_embedding_dimension(basis):
    assert basis.nrows == M_SUB + 1
    assert basis.ncols == M_SUB + 1


def test_volume_is_tau_times_q_to_the_msub_minus_n(basis):
    """Volume of the embedding lattice; the uSVP condition depends on it."""
    gso = GSO.Mat(basis)
    gso.update_gso()
    log_volume = gso.get_log_det(0, basis.nrows) / 2  # get_log_det returns the Gram determinant
    expected = log(SMALL.tau) + (M_SUB - SMALL.n) * log(SMALL.q)
    assert log_volume == pytest.approx(expected, rel=1e-9)
