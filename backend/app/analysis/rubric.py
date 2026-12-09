"""Rule-based rubric. Each function scores one criterion 0-10 and says why, so the
dashboard can show the reasoning instead of a bare number."""

import re

from app.analysis.schema import CriterionScore, JobAnalysis
from app.parsing.schema import ParsedJob


def _mentions(profile_text: str, skill: str) -> bool:
    return re.search(rf"(?<![\w+#]){re.escape(skill.lower())}(?![\w+#])", profile_text) is not None


# (upper bound, score) steps in USD. Rough market bands for freelance software work.
HOURLY_BANDS = [(10, 2), (20, 4), (35, 6), (60, 8)]
FIXED_BANDS = [(100, 1), (300, 3), (1000, 5), (3000, 7), (10000, 9)]


def _band(value: float, bands: list[tuple[int, int]], top: int = 10) -> float:
    for limit, score in bands:
        if value < limit:
            return score
    return top


def score_budget(parsed: ParsedJob) -> CriterionScore:
    """How well the stated pay compares with typical rates (judged on the midpoint)."""
    b = parsed.budget
    if b is None or (b.min is None and b.max is None):
        return CriterionScore(score=5, reason="No budget stated, so pay is unknown.")
    values = [v for v in (b.min, b.max) if v is not None]
    mid = sum(values) / len(values)
    if b.type == "hourly":
        score = _band(mid, HOURLY_BANDS)
        unit = f"{mid:g} {b.currency}/hr"
    else:
        score = _band(mid, FIXED_BANDS)
        unit = f"{mid:g} {b.currency} fixed"
    verdict = "low" if score <= 3 else "fair" if score <= 6 else "strong"
    note = "" if b.currency == "USD" else " (bands assume USD)"
    return CriterionScore(score=score, reason=f"About {unit} is a {verdict} budget{note}.")


def score_client_quality(parsed: ParsedJob) -> CriterionScore:
    """Trust signals from the client's history: payment, rating, spend and hires."""
    c = parsed.client
    known = [v for v in (c.payment_verified, c.rating, c.total_spent, c.hires) if v is not None]
    if not known:
        return CriterionScore(score=5, reason="No client history shown, so quality is unknown.")
    score = 5.0
    notes: list[str] = []
    if c.payment_verified is True:
        score += 1.5
        notes.append("payment verified")
    elif c.payment_verified is False:
        score -= 3
        notes.append("payment not verified")
    if c.rating is not None and (c.reviews or 0) > 0:
        score += (c.rating - 4) * 2
        notes.append(f"rated {c.rating:g} over {c.reviews} reviews")
    if c.total_spent is not None:
        if c.total_spent >= 10_000:
            score += 1.5
        elif c.total_spent >= 1_000:
            score += 0.5
        elif c.total_spent == 0:
            score -= 1
        notes.append(f"{c.total_spent:,.0f} spent")
    if c.hires is not None:
        notes.append(f"{c.hires} hires")
        if c.hires >= 10:
            score += 1
    score = round(min(10.0, max(0.0, score)), 1)
    return CriterionScore(score=score, reason="Client: " + ", ".join(notes) + ".")


COMPETITION_BANDS = [(5, 10), (10, 8), (15, 6), (20, 5), (50, 3)]


def score_competition(parsed: ParsedJob) -> CriterionScore:
    """Fewer rival proposals means a better shot. Reads figures like '10 to 15' or '50+'."""
    numbers = [int(n) for n in re.findall(r"\d+", parsed.proposals or "")]
    if not numbers:
        return CriterionScore(
            score=5, reason="Proposal count not shown, so competition is unknown."
        )
    count = max(numbers)
    if "less than" in (parsed.proposals or "").lower():
        count = max(0, count - 1)
    score = _band(count, COMPETITION_BANDS, top=1)
    return CriterionScore(
        score=score, reason=f"Around {count} proposals so far ({parsed.proposals})."
    )


def score_job(parsed: ParsedJob, profile_text: str) -> JobAnalysis:
    return JobAnalysis(
        skill_fit=score_skill_fit(parsed, profile_text),
        budget=score_budget(parsed),
        client_quality=score_client_quality(parsed),
        competition=score_competition(parsed),
    )


def score_skill_fit(parsed: ParsedJob, profile_text: str) -> CriterionScore:
    """Share of the skills the client asks for that appear in the user's own portfolio."""
    if not parsed.skills:
        return CriterionScore(score=5, reason="The posting lists no skills, so fit is unknown.")
    if not profile_text.strip():
        return CriterionScore(score=5, reason="No portfolio uploaded yet, so fit is unknown.")
    text = profile_text.lower()
    matched = [s for s in parsed.skills if _mentions(text, s)]
    missing = [s for s in parsed.skills if s not in matched]
    score = round(10 * len(matched) / len(parsed.skills), 1)
    reason = f"You show {len(matched)} of {len(parsed.skills)} requested skills"
    if matched:
        reason += f" ({', '.join(matched)})"
    if missing:
        reason += f"; missing: {', '.join(missing)}"
    return CriterionScore(score=score, reason=reason + ".")
