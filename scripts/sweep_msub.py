"""How the smallest successful beta depends on the number of embedded samples m_sub."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lwebonus.attack import as_record, run  # noqa: E402
from lwebonus.instances import generate  # noqa: E402
from lwebonus.params import CALIBRATION, SEED  # noqa: E402

MULTIPLES = (2.0, 2.5, 3.0, 3.5, 4.0)  # m_sub = multiple * n
OUTPUT = ROOT / "results" / "sweep_msub.json"


def main() -> None:
    records: list[dict] = []
    for params in CALIBRATION:
        instance = generate(params, SEED)
        for multiple in MULTIPLES:
            outcome = run(instance, m_sub=int(multiple * params.n), max_beta=60)
            records.append(as_record(outcome, params, SEED))
            OUTPUT.write_text(json.dumps(records, indent=2) + "\n")  # keep partial progress


if __name__ == "__main__":
    main()
