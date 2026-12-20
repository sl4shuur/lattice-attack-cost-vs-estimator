"""Gram-Schmidt profile after LLL, to see where the basis is still q-ary.

The estimator's condition assumes the GSA: log ||b_i*|| falls on a straight line.
A q-ary basis breaks that, because a prefix of the profile sits flat at log q.
"""

import json
from pathlib import Path

from fpylll import GSO

from lwebonus.instances import generate
from lwebonus.lattice import embedding_generators, reduced_basis
from lwebonus.params import BY_NAME, SEED

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "results" / "basis_shape.json"
CASES = (("I2", 80), ("I2", 120), ("I3", 90), ("I3", 135), ("I4", 100), ("I4", 150))
TOLERANCE = 0.01  # a norm counts as q (or as 1) when it is this close


def profile(name: str, m_sub: int) -> dict:
    params = BY_NAME[name]
    instance = generate(params, SEED)
    basis = reduced_basis(
        embedding_generators(instance.matrix[:m_sub], instance.rhs[:m_sub], params.q, params.tau)
    )
    gso = GSO.Mat(basis)
    gso.update_gso()
    norms = [gso.get_r(i, i) ** 0.5 for i in range(basis.nrows)]

    return {
        "name": name,
        "m_sub": m_sub,
        "d": basis.nrows,
        "at_q": sum(1 for norm in norms if abs(norm / params.q - 1) < TOLERANCE),
        "at_one": sum(1 for norm in norms if abs(norm - 1) < TOLERANCE),
        "first_norm": round(norms[0], 2),
        "last_norm": round(norms[-1], 4),
    }


def main() -> None:
    rows = [profile(name, m_sub) for name, m_sub in CASES]
    OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        flat = 100 * row["at_q"] / row["d"]
        print(
            f"{row['name']}  m_sub={row['m_sub']:4d} d={row['d']:4d}  "
            f"norms at q: {row['at_q']:3d} ({flat:4.1f}%)  at 1: {row['at_one']:3d}  "
            f"b1={row['first_norm']}"
        )


if __name__ == "__main__":
    main()
