"""Distribution of the observed beta for I2 over many seeds.

The six-seed study gives I2 a spread of 20, caused by one run at beta = 27.
This runs the same instance over 46 seeds to see how rare such a run is.
"""

import json
from pathlib import Path
from statistics import median, stdev

from lwebonus.attack import M_SUB_MULTIPLE, MAX_BETA, run
from lwebonus.instances import generate
from lwebonus.params import BY_NAME, SEED

ROOT = Path(__file__).resolve().parents[1]
INSTANCE = BY_NAME["I2"]
SEEDS = range(SEED, SEED + 46)
OUTPUT = ROOT / "results" / "i2_seed_tail.json"


def main() -> None:
    rows: list[dict] = []
    for seed in SEEDS:
        outcome = run(
            generate(INSTANCE, seed),
            m_sub=M_SUB_MULTIPLE * INSTANCE.n,
            max_beta=MAX_BETA,
            log=lambda _: None,
        )
        rows.append({"seed": seed, "beta": outcome.beta, "seconds": round(outcome.seconds, 2)})
        OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")  # keep partial progress

    betas = [row["beta"] for row in rows if row["beta"] is not None]
    middle = median(betas)
    near = sum(1 for beta in betas if abs(beta - middle) <= 5)
    print(f"{len(betas)} of {len(rows)} seeds solved")
    print(f"median {middle}, sd {stdev(betas):.1f}, min {min(betas)}, max {max(betas)}")
    print(f"within +-5 of the median: {near}/{len(betas)} ({100 * near / len(betas):.0f}%)")


if __name__ == "__main__":
    main()
