"""Command line entry point: run the primal attack on one instance and store the result."""

import argparse
import json
from pathlib import Path

from .attack import as_record, run
from .instances import generate
from .params import BY_NAME, SEED

RESULTS = Path(__file__).resolve().parents[2] / "results"
M_SUB_MULTIPLE = 3  # m_sub = 3n: as good as 4n in the sweep and twice as fast


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=sorted(BY_NAME), help="instance to attack")
    parser.add_argument("--m-sub", type=int, default=None, help="samples to embed (default: 3n)")
    parser.add_argument("--max-beta", type=int, default=60)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--out", type=Path, default=None, help="where to write the JSON result")
    args = parser.parse_args(argv)

    params = BY_NAME[args.name]
    instance = generate(params, args.seed)
    m_sub = args.m_sub if args.m_sub is not None else M_SUB_MULTIPLE * params.n

    outcome = run(instance, m_sub=m_sub, max_beta=args.max_beta, step=args.step)

    path = args.out or RESULTS / "attack" / f"{params.name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(as_record(outcome, params, args.seed), indent=2) + "\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
