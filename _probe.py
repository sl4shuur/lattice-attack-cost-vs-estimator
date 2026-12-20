import sys
from pathlib import Path

sys.path.insert(0, str(Path("lattice-estimator").resolve()))
from estimator import LWE, ND
from estimator.lwe_parameters import LWEParameters
from sage.all import oo

lwe = LWEParameters.normalize(
    LWE.Parameters(n=40, q=1601, m=1600, Xs=ND.UniformMod(1601), Xe=ND.DiscreteGaussian(6.3871))
)
print("normalized:", lwe)
for beta in (2, 5, 10, 20, 30, 39, 40):
    cost = LWE.primal_usvp.cost_gsa(beta=beta, params=lwe, m=lwe.m)
    print(f"beta={beta:3d} -> rop={cost['rop']} d={cost.get('d')}")
