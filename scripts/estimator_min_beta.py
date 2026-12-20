"""Smallest beta the estimator's own uSVP condition allows, below its search floor of 40.

primal_usvp never searches below beta = 40, but the root-Hermite factors it uses for
beta <= 40 are a measured table (estimator/reduction.py, ReductionCost._delta), so the
condition itself is still defined there. This evaluates it directly.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lattice-estimator"))

from estimator import LWE, ND  # noqa: E402
from estimator.lwe_parameters import LWEParameters  # noqa: E402
from sage.all import oo  # noqa: E402

from lwebonus.params import ALL_PARAMS  # noqa: E402

OUTPUT = ROOT / "results" / "estimator_min_beta.json"
BETA_RANGE = range(2, 61)


def normalized(params) -> tuple[LWEParameters, int]:
    """Same preparation primal_usvp does: normal form, plus n extra samples if the secret fits."""
    lwe = LWEParameters.normalize(
        LWE.Parameters(
            n=params.n,
            q=params.q,
            m=params.m,
            Xs=ND.UniformMod(params.q),
            Xe=ND.DiscreteGaussian(params.sigma),
            tag=params.name,
        )
    )
    samples = lwe.m + lwe.n if lwe.Xs <= lwe.Xe else lwe.m
    return lwe, samples


def scan(params) -> dict:
    """Smallest feasible beta, and the beta its cost model likes best."""
    lwe, samples = normalized(params)
    feasible = []
    for beta in BETA_RANGE:
        cost = LWE.primal_usvp.cost_gsa(beta=beta, params=lwe, m=samples)
        if cost["rop"] != oo:
            feasible.append((beta, int(cost["d"]), float(cost["rop"])))

    smallest = feasible[0]
    cheapest = min(feasible, key=lambda item: item[2])
    return {
        "name": params.name,
        "min_beta": smallest[0],
        "min_beta_d": smallest[1],
        "cheapest_beta": cheapest[0],
        "cheapest_beta_d": cheapest[1],
    }


def main() -> None:
    rows = [scan(params) for params in ALL_PARAMS]
    OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        print(
            f"{row['name']}  smallest feasible beta={row['min_beta']:3d} (d={row['min_beta_d']:4d})"
            f"   cheapest beta={row['cheapest_beta']:3d} (d={row['cheapest_beta_d']:4d})"
        )


if __name__ == "__main__":
    main()
