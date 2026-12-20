"""Command line entry point: run the primal attack on one instance and store the result."""

import argparse
import json
from pathlib import Path

from .attack import AttackOutcome, run
from .instances import generate
from .params import BY_NAME, SEED, LweParams

RESULTS = Path(__file__).resolve().parents[2] / "results"
ESTIMATOR_FILE = RESULTS / "estimator.json"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=sorted(BY_NAME), help="instance to attack")
    parser.add_argument(
        "--m-sub", type=int, default=None, help="samples to embed (default: estimator d - 1)"
    )
    parser.add_argument("--max-beta", type=int, default=60)
    parser.add_argument("--step", type=int, default=2)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--out", type=Path, default=None, help="where to write the JSON result")
    args = parser.parse_args(argv)

    params = BY_NAME[args.name]
    instance = generate(params, args.seed)
    m_sub = args.m_sub if args.m_sub is not None else estimator_dimension(params.name) - 1

    outcome = run(instance, m_sub=m_sub, max_beta=args.max_beta, step=args.step)

    path = args.out or RESULTS / "attack" / f"{params.name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload(outcome, params, args.seed), indent=2) + "\n")
    print(f"wrote {path}")


def estimator_dimension(name: str) -> int:
    """Embedding dimension d predicted by lattice-estimator for this instance."""
    rows = json.loads(ESTIMATOR_FILE.read_text())
    return next(row["d"] for row in rows if row["name"] == name)


def payload(outcome: AttackOutcome, params: LweParams, seed: int) -> dict:
    return {
        "name": outcome.name,
        "seed": seed,
        "n": params.n,
        "alpha": params.alpha,
        "q": params.q,
        "m": params.m,
        "sigma": round(params.sigma, 4),
        "tau": params.tau,
        "m_sub": outcome.m_sub,
        "d": outcome.d,
        "beta": outcome.beta,
        "seconds": round(outcome.seconds, 2),
        "residual": outcome.residual.as_dict() if outcome.residual else None,
    }


if __name__ == "__main__":
    main()
