from app.models import Job

MAX_TITLE = 120


def _budget(job: Job) -> str | None:
    parsed = job.parsed or {}
    budget = parsed.get("budget") or {}
    values = [v for v in (budget.get("min"), budget.get("max")) if v is not None]
    if not values:
        return None
    amount = "-".join(dict.fromkeys(f"{v:g}" for v in values))
    suffix = "/hr" if budget.get("type") == "hourly" else ""
    return f"{amount} {budget.get('currency') or 'USD'}{suffix}"


def format_job_alert(job: Job) -> str:
    """Plain-text Telegram message: title, score, budget and the link."""
    title = (job.title or job.raw_text.strip().splitlines()[0])[:MAX_TITLE]
    overall = (job.analysis or {}).get("overall")
    lines = [f"New strong match: {title}"]
    if overall is not None:
        lines.append(f"Score: {overall:.1f}/10")
    budget = _budget(job)
    if budget:
        lines.append(f"Budget: {budget}")
    if job.platform:
        lines.append(f"Platform: {job.platform}")
    if job.url:
        lines.append(job.url)
    return "\n".join(lines)
