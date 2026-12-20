"""The stored record must carry every field that scripts/report.py reads."""

from lwebonus.attack import AttackOutcome, as_record
from lwebonus.params import BY_NAME, SEED
from lwebonus.verify import Residual

REPORT_FIELDS = {"name", "n", "alpha", "m_sub", "d", "beta", "seconds", "m", "residual"}
RESIDUAL_FIELDS = {"l2", "sigma_sqrt_m", "linf", "matches_planted_secret"}


def test_record_has_the_fields_the_report_reads():
    check = Residual(l2=1.0, linf=2, sigma_sqrt_m=3.0, accepted=True, matches_planted_secret=True)
    outcome = AttackOutcome(name="I1", m_sub=120, beta=3, seconds=0.8, residual=check)

    record = as_record(outcome, BY_NAME["I1"], SEED)

    assert record.keys() >= REPORT_FIELDS
    assert record["residual"].keys() >= RESIDUAL_FIELDS
    assert record["d"] == 121


def test_record_of_a_failed_run_has_no_residual():
    outcome = AttackOutcome(name="I1", m_sub=120, beta=None, seconds=9.0, residual=None)
    record = as_record(outcome, BY_NAME["I1"], SEED)
    assert record["beta"] is None
    assert record["residual"] is None
