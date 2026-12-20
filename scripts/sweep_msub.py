"""How the smallest successful beta depends on the number of embedded samples m_sub."""

import json
from pathlib import Path

from lwebonus.attack import MAX_BETA, as_record, run
from lwebonus.instances import generate
from lwebonus.params import CALIBRATION, SEED

ROOT = Path(__file__).resolve().parents[1]

MULTIPLES = (2.0, 2.5, 3.0, 3.5, 4.0)  # m_sub = multiple * n
OUTPUT = ROOT / "results" / "sweep_msub.json"


def main() -> None:
    records: list[dict] = []
    for params in CALIBRATION:
        instance = generate(params, SEED)
        for multiple in MULTIPLES:
            outcome = run(instance, m_sub=int(multiple * params.n), max_beta=MAX_BETA)
            records.append(as_record(outcome, params, SEED))
            OUTPUT.write_text(json.dumps(records, indent=2) + "\n")  # keep partial progress


if __name__ == "__main__":
    main()
