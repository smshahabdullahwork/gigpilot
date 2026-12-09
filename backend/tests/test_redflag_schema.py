from app.redflags.schema import RedFlag, RedFlagReport, Severity


def _flag(code: str, severity: Severity) -> RedFlag:
    return RedFlag(code=code, severity=severity, reason="r")


def test_severity_ranks_in_order():
    assert Severity.LOW.rank < Severity.MEDIUM.rank < Severity.HIGH.rank


def test_max_severity_picks_the_worst():
    report = RedFlagReport(flags=[_flag("a", Severity.LOW), _flag("b", Severity.HIGH)])
    assert report.max_severity == Severity.HIGH


def test_empty_report_has_no_severity():
    assert RedFlagReport().max_severity is None
