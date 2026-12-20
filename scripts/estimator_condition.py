"""Evaluate the estimator's own uSVP condition, including below its search floor of 40.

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

from lwebonus.params import ALL_PARAMS, CALIBRATION  # noqa: E402

MIN_BETA_OUTPUT = ROOT / "results" / "estimator_min_beta.json"
SWEEP_OUTPUT = ROOT / "results" / "condition_vs_sweep.json"
BETA_RANGE = range(2, 121)  # wide enough that no sweep point comes back empty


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


def smallest_feasible_beta(lwe: LWEParameters, samples: int, tau: int, d: int | None) -> int | None:
    """Lowest beta satisfying the condition, at a fixed d or at the d the estimator picks."""
    for beta in BETA_RANGE:
        cost = LWE.primal_usvp.cost_gsa(beta=beta, params=lwe, m=samples, tau=tau, d=d)
        if cost["rop"] != oo:
            return beta
    return None


def against_sweep(params) -> list[dict]:
    """The condition at the exact dimensions the m_sub sweep used."""
    lwe, samples = normalized(params)
    rows = []
    for run in json.loads((ROOT / "results" / "sweep_msub.json").read_text()):
        if run["name"] != params.name:
            continue
        rows.append(
            {
                "name": params.name,
                "m_sub": run["m_sub"],
                "d": run["d"],
                "condition_beta": smallest_feasible_beta(lwe, samples, params.tau, run["d"]),
                "measured_beta": run["beta"],
            }
        )
    return rows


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
    MIN_BETA_OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")
    paired = [row for params in CALIBRATION for row in against_sweep(params)]
    SWEEP_OUTPUT.write_text(json.dumps(paired, indent=2) + "\n")
    for row in rows:
        print(
            f"{row['name']}  smallest feasible beta={row['min_beta']:3d} (d={row['min_beta_d']:4d})"
            f"   cheapest beta={row['cheapest_beta']:3d} (d={row['cheapest_beta_d']:4d})"
        )
    print()
    for row in paired:
        print(
            f"{row['name']}  m_sub={row['m_sub']:4d} d={row['d']:4d}  "
            f"condition={str(row['condition_beta']):>4s}  measured={str(row['measured_beta']):>4s}"
        )


if __name__ == "__main__":
    main()
