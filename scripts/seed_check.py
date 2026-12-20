"""Spread of the observed beta over several instance seeds, at the usual m_sub = 3n."""

import json
from pathlib import Path

from lwebonus.attack import M_SUB_MULTIPLE, MAX_BETA, as_record, run
from lwebonus.instances import generate
from lwebonus.params import ALL_PARAMS, SEED

ROOT = Path(__file__).resolve().parents[1]

EXTRA_SEEDS = tuple(SEED + offset for offset in range(1, 6))
OUTPUT = ROOT / "results" / "seed_check.json"


def main() -> None:
    records: list[dict] = []
    for seed in EXTRA_SEEDS:
        for params in ALL_PARAMS:
            outcome = run(
                generate(params, seed), m_sub=M_SUB_MULTIPLE * params.n, max_beta=MAX_BETA
            )
            records.append(as_record(outcome, params, seed))
            OUTPUT.write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
