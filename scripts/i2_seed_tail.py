"""Distribution of the observed beta for I2 over many seeds, at two dimensions.

At m_sub = 3n it sizes the tail that produced the single beta = 27 run.
At m_sub = 2n it shows how much of the gap to the estimator's condition is seed luck.
"""

import json
from pathlib import Path
from statistics import median, stdev

from lwebonus.attack import MAX_BETA, run
from lwebonus.instances import generate
from lwebonus.params import BY_NAME, SEED

ROOT = Path(__file__).resolve().parents[1]
INSTANCE = BY_NAME["I2"]
# (m_sub, how many seeds): 2n runs are slow when they fail, so fewer of them.
CONFIGS = ((3 * INSTANCE.n, 46), (2 * INSTANCE.n, 10))
OUTPUT = ROOT / "results" / "i2_seed_tail.json"


def main() -> None:
    rows: list[dict] = []
    for m_sub, seed_count in CONFIGS:
        for seed in range(SEED, SEED + seed_count):
            outcome = run(
                generate(INSTANCE, seed), m_sub=m_sub, max_beta=MAX_BETA, log=lambda _: None
            )
            rows.append(
                {
                    "m_sub": m_sub,
                    "seed": seed,
                    "beta": outcome.beta,
                    "seconds": round(outcome.seconds, 2),
                }
            )
            OUTPUT.write_text(json.dumps(rows, indent=2) + "\n")  # keep partial progress
        report(rows, m_sub)


def report(rows: list[dict], m_sub: int) -> None:
    done = [row["beta"] for row in rows if row["m_sub"] == m_sub and row["beta"] is not None]
    total = sum(1 for row in rows if row["m_sub"] == m_sub)
    middle = median(done)
    near = sum(1 for beta in done if abs(beta - middle) <= 5)
    print(f"m_sub={m_sub}: {len(done)} of {total} seeds solved below beta {MAX_BETA}")
    print(f"  median {middle}, sd {stdev(done):.1f}, min {min(done)}, max {max(done)}")
    print(f"  within +-5 of the median: {near}/{len(done)}")


if __name__ == "__main__":
    main()
