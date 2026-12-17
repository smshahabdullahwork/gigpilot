from app.models import Job
from app.redflags.schema import Severity


def has_high_red_flag(job: Job) -> bool:
    """True when the stored scam check found at least one high severity flag."""
    flags = (job.red_flags or {}).get("flags") or []
    return any(f.get("severity") == Severity.HIGH for f in flags)


def is_worth_alerting(job: Job, min_score: float) -> bool:
    """A job is alert-worthy when it is analysed, scores high enough and has no high red flag."""
    if not job.analysis:
        return False
    overall = job.analysis.get("overall")
    if overall is None or overall < min_score:
        return False
    return not has_high_red_flag(job)
