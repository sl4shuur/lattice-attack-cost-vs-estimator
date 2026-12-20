"""Run lattice-estimator's LWE.primal_usvp on I1-I6 and store beta, d and delta."""

import json
import sys
from math import log2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lattice-estimator"))
sys.path.insert(0, str(ROOT / "src"))

from estimator import LWE, ND  # noqa: E402

from lwebonus.params import ALL_PARAMS  # noqa: E402

OUTPUT = ROOT / "results" / "estimator.json"


def predict(params) -> dict:
    """Secret is uniform mod q, error is a discrete Gaussian with stddev alpha*q/sqrt(2*pi)."""
    lwe = LWE.Parameters(
        n=params.n,
        q=params.q,
        m=params.m,
        Xs=ND.UniformMod(params.q),
        Xe=ND.DiscreteGaussian(params.sigma),
        tag=params.name,
    )
    cost = LWE.primal_usvp(lwe, log_level=99)
    return {
        "name": params.name,
        "n": params.n,
        "alpha": params.alpha,
        "q": params.q,
        "sigma": round(params.sigma, 4),
        "beta": int(cost["beta"]),
        "d": int(cost["d"]),
        "delta": float(cost["delta"]),
        "log2_rop": round(log2(float(cost["rop"])), 2),
    }


def main() -> None:
    predictions = [predict(params) for params in ALL_PARAMS]
    OUTPUT.write_text(json.dumps(predictions, indent=2) + "\n")
    for row in predictions:
        print(
            f"{row['name']}  n={row['n']:3d}  alpha={row['alpha']:.3f}  "
            f"beta={row['beta']:3d}  d={row['d']:4d}  log2(rop)={row['log2_rop']:.1f}"
        )


if __name__ == "__main__":
    main()
