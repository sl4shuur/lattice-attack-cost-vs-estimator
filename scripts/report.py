"""Build the summary table and the comparison plot from the stored results."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lwebonus.model import BetaModel, fit  # noqa: E402
from lwebonus.params import ALL_PARAMS, BY_NAME, CALIBRATION  # noqa: E402

RESULTS = ROOT / "results"


def load_attacks() -> dict[str, dict]:
    return {
        path.stem: json.loads(path.read_text())
        for path in sorted((RESULTS / "attack").glob("*.json"))
    }


def load_estimator() -> dict[str, dict]:
    return {row["name"]: row for row in json.loads((RESULTS / "estimator.json").read_text())}


def fit_model(attacks: dict[str, dict]) -> BetaModel:
    """Least squares on the five calibration instances only."""
    return fit([(params, attacks[params.name]["beta"]) for params in CALIBRATION])


COLUMNS = (
    "inst",
    "n",
    "alpha",
    "m_sub",
    "d",
    "model beta",
    "estimator beta",
    "observed beta",
    "time (s)",
)


def table(attacks, estimator, model: BetaModel) -> str:
    head = "| " + " | ".join(COLUMNS) + " |"
    rule = "|" + "---|" * len(COLUMNS)
    rows = [
        _row(params, attacks[params.name], estimator[params.name], model)
        for params in done(attacks)
    ]
    return "\n".join([head, rule, *rows]) + "\n"


def _row(params, run: dict, prediction: dict, model: BetaModel) -> str:
    cells = (
        params.name,
        params.n,
        f"{params.alpha:.3f}",
        run["m_sub"],
        run["d"],
        f"{model.predict(params):.1f}",
        prediction["beta"],
        run["beta"],
        f"{run['seconds']:.1f}",
    )
    return "| " + " | ".join(str(cell) for cell in cells) + " |"


VERIFY_COLUMNS = ("inst", "m", "L2 norm of e", "sigma*sqrt(m)", "max abs e_i", "secret matches")


def verification_table(attacks: dict[str, dict]) -> str:
    """Residual of the recovered secret, measured on all m samples."""
    head = "| " + " | ".join(VERIFY_COLUMNS) + " |"
    rule = "|" + "---|" * len(VERIFY_COLUMNS)
    rows = [_verify_row(attacks[params.name]) for params in done(attacks)]
    return "\n".join([head, rule, *rows]) + "\n"


def _verify_row(run: dict) -> str:
    check = run["residual"]
    cells = (
        run["name"],
        run["m"],
        f"{check['l2']:.1f}",
        f"{check['sigma_sqrt_m']:.1f}",
        check["linf"],
        "yes" if check["matches_planted_secret"] else "no",
    )
    return "| " + " | ".join(str(cell) for cell in cells) + " |"


def plot(attacks, estimator, model: BetaModel, path: Path) -> None:
    names = [params.name for params in done(attacks)]
    observed = [attacks[name]["beta"] for name in names]
    predicted = [model.predict(BY_NAME[name]) for name in names]
    estimated = [estimator[name]["beta"] for name in names]

    figure, axes = plt.subplots(figsize=(7, 4.2))
    axes.plot(names, estimated, "s--", label="lattice-estimator", color="#c44e52")
    axes.plot(names, predicted, "^--", label="empirical model (fit on I1-I5)", color="#dd8452")
    axes.plot(names, observed, "o-", label="observed (fpylll)", color="#4c72b0")
    axes.axvspan(4.5, 5.5, color="#000000", alpha=0.05)
    axes.annotate("hold-out", xy=(5, max(estimated) - 2), ha="center", fontsize=9, color="#555555")
    axes.set_xlabel("instance")
    axes.set_ylabel("BKZ block size beta")
    axes.set_title("Predicted vs. observed block size")
    axes.grid(axis="y", alpha=0.3)
    axes.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(path, dpi=150)


def done(attacks: dict[str, dict]) -> list:
    """Instances that already have an attack result, in assignment order."""
    return [params for params in ALL_PARAMS if params.name in attacks]


def main() -> None:
    attacks, estimator = load_attacks(), load_estimator()
    model = fit_model(attacks)

    summary = RESULTS / "summary.md"
    summary.write_text(
        "# Summary\n\n"
        f"Empirical model fitted on I1-I5: "
        f"beta = {model.slope:.3f} * n/ln(q/sigma) {model.intercept:+.3f}\n\n"
        "## Block size\n\n" + table(attacks, estimator, model) + "\n"
        "## Verification on all m samples\n\n" + verification_table(attacks)
    )
    plot(attacks, estimator, model, RESULTS / "summary.png")
    (RESULTS / "model.json").write_text(json.dumps(model.as_dict(), indent=2) + "\n")
    print(summary.read_text())


if __name__ == "__main__":
    main()
