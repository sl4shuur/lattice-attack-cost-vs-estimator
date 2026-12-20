"""Check how the error width must be passed to the estimator.

Three ways to express the task's sigma = alpha*q/sqrt(2*pi), run through primal_usvp:
  A  ND.DiscreteGaussian(sigma)          - sigma as a standard deviation (what we use)
  B  ND.DiscreteGaussianAlpha(alpha, q)  - the estimator's own alpha shortcut
  C  ND.DiscreteGaussian(alpha*q)        - the mistake: alpha*q taken as the standard deviation
"""

import json
import sys
from math import log2, pi, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lattice-estimator"))

from estimator import LWE, ND  # noqa: E402
from estimator.nd import sigmaf, stddevf  # noqa: E402

from lwebonus.params import ALL_PARAMS, LweParams  # noqa: E402

OUTPUT = ROOT / "results" / "sigma_check.json"


def widths(params: LweParams) -> dict:
    """The three standard deviations, as the estimator itself reports them."""
    sigma = params.alpha * params.q / sqrt(2 * pi)
    return {
        "name": params.name,
        "q": params.q,
        "alpha": params.alpha,
        "stddev_a": float(ND.DiscreteGaussian(sigma).stddev),
        "stddev_b": float(ND.DiscreteGaussianAlpha(params.alpha, params.q).stddev),
        "stddev_c": float(ND.DiscreteGaussian(params.alpha * params.q).stddev),
    }


def cost(params: LweParams, error) -> dict:
    lwe = LWE.Parameters(n=params.n, q=params.q, m=params.m, Xs=ND.UniformMod(params.q), Xe=error)
    out = LWE.primal_usvp(lwe)
    return {"d": int(out["d"]), "log2_rop": round(log2(float(out["rop"])), 1)}


def scan() -> list[dict]:
    rows = []
    for params in ALL_PARAMS:
        sigma = params.alpha * params.q / sqrt(2 * pi)
        row = widths(params)
        row["cost_a"] = cost(params, ND.DiscreteGaussian(sigma))
        row["cost_c"] = cost(params, ND.DiscreteGaussian(params.alpha * params.q))
        rows.append(row)
    return rows


def main() -> None:
    # The two conversions the estimator uses, from estimator/nd.py lines 35 and 65.
    print(f"stddevf(1.0) = {float(stddevf(1.0)):.6f}   1/sqrt(2*pi) = {1 / sqrt(2 * pi):.6f}")
    print(f"sigmaf(1.0)  = {float(sigmaf(1.0)):.6f}   sqrt(2*pi)   = {sqrt(2 * pi):.6f}")
    print()
    header = f"{'inst':5} {'A':>8} {'B':>8} {'C':>8} | {'A: d':>5} {'A: rop':>7}"
    print(f"{header} {'C: d':>5} {'C: rop':>7}")
    rows = scan()
    for row in rows:
        print(
            f"{row['name']:5} {row['stddev_a']:8.3f} {row['stddev_b']:8.3f} {row['stddev_c']:8.3f}"
            f" | {row['cost_a']['d']:5} {row['cost_a']['log2_rop']:7.1f}"
            f" {row['cost_c']['d']:5} {row['cost_c']['log2_rop']:7.1f}"
        )
    OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
