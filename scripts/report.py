"""Build the summary table and the comparison plot from the stored results."""

import json
from pathlib import Path
from statistics import mean

import matplotlib

from lwebonus.model import BetaModel, fit
from lwebonus.params import ALL_PARAMS, BY_NAME, CALIBRATION, HOLDOUT, SEED, LweParams

matplotlib.use("Agg")  # the container has no display

import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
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


def markdown_table(columns: tuple[str, ...], rows: list[tuple]) -> str:
    head = "| " + " | ".join(columns) + " |"
    rule = "|" + "---|" * len(columns)
    body = ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join([head, rule, *body]) + "\n"


BLOCK_SIZE_COLUMNS = (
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
VERIFY_COLUMNS = ("inst", "m", "L2 norm of e", "sigma*sqrt(m)", "max abs e_i", "secret matches")


def block_size_table(attacks: dict, estimator: dict, model: BetaModel) -> str:
    rows = [
        _block_size_cells(params, attacks[params.name], estimator[params.name], model)
        for params in with_results(attacks)
    ]
    return markdown_table(BLOCK_SIZE_COLUMNS, rows)


def verification_table(attacks: dict[str, dict]) -> str:
    """Residual of the recovered secret, measured on all m samples."""
    return markdown_table(
        VERIFY_COLUMNS, [_verify_cells(attacks[p.name]) for p in with_results(attacks)]
    )


def _block_size_cells(params: LweParams, run: dict, prediction: dict, model: BetaModel) -> tuple:
    return (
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


def _verify_cells(run: dict) -> tuple:
    check = run["residual"]
    return (
        run["name"],
        run["m"],
        f"{check['l2']:.1f}",
        f"{check['sigma_sqrt_m']:.1f}",
        check["linf"],
        "yes" if check["matches_planted_secret"] else "no",
    )


def plot(attacks: dict, estimator: dict, model: BetaModel, path: Path) -> None:
    names = [params.name for params in with_results(attacks)]
    observed = [attacks[name]["beta"] for name in names]
    predicted = [model.predict(BY_NAME[name]) for name in names]
    estimated = [estimator[name]["beta"] for name in names]

    figure, axes = plt.subplots(figsize=(7, 4.2))
    axes.plot(names, estimated, "s--", label="lattice-estimator (40 is its floor)", color="#c44e52")
    axes.plot(names, predicted, "^--", label="empirical model (fit on I1-I5)", color="#dd8452")
    axes.plot(names, observed, "o-", label="observed (fpylll)", color="#4c72b0")
    hold_out = names.index(HOLDOUT.name) if HOLDOUT.name in names else None
    if hold_out is not None:
        axes.axvspan(hold_out - 0.5, hold_out + 0.5, color="#000000", alpha=0.05)
        axes.annotate(
            "hold-out",
            xy=(hold_out, max(estimated) - 2),
            ha="center",
            fontsize=9,
            color="#555555",
        )
    axes.set_xlabel("instance")
    axes.set_ylabel("BKZ block size beta")
    axes.set_title("Predicted vs. observed block size")
    axes.grid(axis="y", alpha=0.3)
    axes.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(path, dpi=150)


def with_results(attacks: dict[str, dict]) -> list[LweParams]:
    """Instances that already have an attack result, in assignment order."""
    return [params for params in ALL_PARAMS if params.name in attacks]


def plot_sweep(path: Path) -> None:
    """beta against m_sub/n, the measurement behind the m_sub = 3n rule."""
    rows = json.loads((RESULTS / "sweep_msub.json").read_text())
    figure, axes = plt.subplots(figsize=(7, 4.2))
    for params in CALIBRATION:
        points = [r for r in rows if r["name"] == params.name and r["beta"] is not None]
        axes.plot(
            [r["m_sub"] / r["n"] for r in points],
            [r["beta"] for r in points],
            "o-",
            label=params.name,
        )
    axes.axvline(3.0, color="#555555", linestyle=":", linewidth=1)
    axes.annotate("rule: 3n", xy=(3.02, 45), fontsize=9, color="#555555")
    axes.set_xlabel("m_sub / n")
    axes.set_ylabel("BKZ block size beta")
    axes.set_title("Block size against the number of embedded samples")
    axes.grid(axis="y", alpha=0.3)
    axes.legend(frameon=False, ncol=5)
    figure.tight_layout()
    figure.savefig(path, dpi=150)


SEED_COLUMNS = ("inst", "runs", "min beta", "max beta", "mean beta", "model beta")


def betas_per_seed(attacks: dict[str, dict]) -> dict[str, list[int]]:
    """Observed beta for every seed we ran, starting with the main one."""
    per_instance = {name: [run["beta"]] for name, run in attacks.items()}
    for row in json.loads((RESULTS / "seed_check.json").read_text()):
        per_instance[row["name"]].append(row["beta"])
    return per_instance


def seed_table(attacks: dict[str, dict], model: BetaModel) -> str:
    rows = []
    per_instance = betas_per_seed(attacks)
    for params in with_results(attacks):
        betas = per_instance[params.name]
        rows.append(
            (
                params.name,
                len(betas),
                min(betas),
                max(betas),
                f"{mean(betas):.1f}",
                f"{model.predict(params):.1f}",
            )
        )
    return markdown_table(SEED_COLUMNS, rows)


def seed_errors(attacks: dict[str, dict], model: BetaModel) -> tuple[float, float]:
    """Rms error of the model against the main run and against the mean over seeds."""
    per_instance = betas_per_seed(attacks)
    single, averaged = [], []
    for params in with_results(attacks):
        betas = per_instance[params.name]
        single.append(betas[0] - model.predict(params))
        averaged.append(mean(betas) - model.predict(params))
    return _rms(single), _rms(averaged)


def _rms(values: list[float]) -> float:
    return (sum(value * value for value in values) / len(values)) ** 0.5


def formula(model: BetaModel) -> str:
    sign = "-" if model.intercept < 0 else "+"
    return f"{model.slope:.3f} * n/ln(q/sigma) {sign} {abs(model.intercept):.3f}"


def main() -> None:
    attacks, estimator = load_attacks(), load_estimator()
    model = fit_model(attacks)
    single, averaged = seed_errors(attacks, model)

    summary = RESULTS / "summary.md"
    summary.write_text(
        "# Summary\n\n"
        f"Empirical model fitted on I1-I5: beta = {formula(model)}\n\n"
        "## Block size\n\n" + block_size_table(attacks, estimator, model) + "\n"
        "`estimator beta` is 40 everywhere because 40 is the lowest value "
        "`primal_usvp` can return.\n\n"
        "## Verification on all m samples\n\n" + verification_table(attacks) + "\n"
        "## Noise between seeds\n\n" + seed_table(attacks, model) + "\n"
        f"Rms error of the model: {single:.2f} against the seed {SEED} run, "
        f"{averaged:.2f} against the mean over seeds.\n"
    )
    plot(attacks, estimator, model, RESULTS / "summary.png")
    plot_sweep(RESULTS / "sweep.png")
    (RESULTS / "model.json").write_text(json.dumps(model.as_dict(), indent=2) + "\n")
    print(summary.read_text())


if __name__ == "__main__":
    main()
