"""How the smallest successful beta depends on the number of embedded samples m_sub."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lwebonus.attack import run  # noqa: E402
from lwebonus.instances import generate  # noqa: E402
from lwebonus.params import CALIBRATION, SEED  # noqa: E402

MULTIPLES = (2.0, 2.5, 3.0, 3.5, 4.0)  # m_sub = multiple * n
MAX_BETA = 60
OUTPUT = ROOT / "results" / "sweep_msub.json"


def main() -> None:
    rows: list[dict] = []
    for params in CALIBRATION:
        instance = generate(params, SEED)
        for multiple in MULTIPLES:
            m_sub = min(int(multiple * params.n), params.m)
            outcome = run(instance, m_sub=m_sub, max_beta=MAX_BETA, step=2)
            rows.append(
                {
                    "name": params.name,
                    "n": params.n,
                    "alpha": params.alpha,
                    "m_sub": m_sub,
                    "d": outcome.d,
                    "beta": outcome.beta,
                    "seconds": round(outcome.seconds, 2),
                    "verified": bool(outcome.residual and outcome.residual.accepted),
                }
            )
            OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")  # keep partial progress


if __name__ == "__main__":
    main()
