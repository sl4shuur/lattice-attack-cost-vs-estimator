"""Run lattice-estimator's LWE.primal_usvp on I1-I6 and on Kyber512."""

import json
import sys
from math import log2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lattice-estimator"))

from estimator import LWE, ND, schemes  # noqa: E402

from lwebonus.params import ALL_PARAMS, LweParams  # noqa: E402

OUTPUT = ROOT / "results" / "estimator.json"
KYBER_OUTPUT = ROOT / "results" / "kyber512.json"
QUIET = 99  # log level high enough to silence the estimator's own logging


def cost_fields(cost) -> dict:
    return {
        "beta": int(cost["beta"]),
        "d": int(cost["d"]),
        "delta": float(cost["delta"]),
        "log2_rop": round(log2(float(cost["rop"])), 2),
    }


def predict(params: LweParams) -> dict:
    """Secret is uniform mod q, error is a discrete Gaussian with stddev alpha*q/sqrt(2*pi)."""
    lwe = LWE.Parameters(
        n=params.n,
        q=params.q,
        m=params.m,
        Xs=ND.UniformMod(params.q),
        Xe=ND.DiscreteGaussian(params.sigma),
        tag=params.name,
    )
    head = {"name": params.name, "n": params.n, "alpha": params.alpha, "q": params.q}
    return {
        **head,
        "sigma": round(params.sigma, 4),
        **cost_fields(LWE.primal_usvp(lwe, log_level=QUIET)),
    }


def kyber512() -> dict:
    """ML-KEM-512 for reference only; it is never attacked here."""
    head = {"name": "Kyber512", "n": int(schemes.Kyber512.n), "q": int(schemes.Kyber512.q)}
    return {**head, **cost_fields(LWE.primal_usvp(schemes.Kyber512, log_level=QUIET))}


def main() -> None:
    predictions = [predict(params) for params in ALL_PARAMS]
    OUTPUT.write_text(json.dumps(predictions, indent=2) + "\n")
    kyber = kyber512()
    KYBER_OUTPUT.write_text(json.dumps(kyber, indent=2) + "\n")

    for row in predictions:
        print(
            f"{row['name']}  n={row['n']:3d}  alpha={row['alpha']:.3f}  "
            f"beta={row['beta']:3d}  d={row['d']:4d}  log2(rop)={row['log2_rop']:.1f}"
        )
    print(f"Kyber512  n={kyber['n']}  beta={kyber['beta']}  d={kyber['d']}")


if __name__ == "__main__":
    main()
