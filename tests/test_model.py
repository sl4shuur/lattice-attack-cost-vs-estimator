import pytest

from lwebonus.model import BetaModel, fit, hardness
from lwebonus.params import BY_NAME, CALIBRATION


def test_hardness_grows_with_n_and_shrinks_with_alpha():
    # Same alpha, larger n -> harder.
    assert hardness(BY_NAME["I4"]) > hardness(BY_NAME["I1"])
    # Same n, larger alpha -> harder.
    assert hardness(BY_NAME["I2"]) > hardness(BY_NAME["I1"])


def test_fit_recovers_an_exact_line():
    truth = BetaModel(slope=3.0, intercept=-5.0)
    samples = [(params, truth.predict(params)) for params in CALIBRATION]
    fitted = fit(samples)
    assert fitted.slope == pytest.approx(3.0)
    assert fitted.intercept == pytest.approx(-5.0)
