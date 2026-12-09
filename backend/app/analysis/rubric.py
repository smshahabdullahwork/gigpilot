"""Rule-based rubric. Each function scores one criterion 0-10 and says why, so the
dashboard can show the reasoning instead of a bare number."""

import re

from app.analysis.schema import CriterionScore
from app.parsing.schema import ParsedJob


def _mentions(profile_text: str, skill: str) -> bool:
    return re.search(rf"(?<![\w+#]){re.escape(skill.lower())}(?![\w+#])", profile_text) is not None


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
