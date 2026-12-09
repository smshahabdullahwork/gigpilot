from app.analysis.rubric import score_skill_fit
from app.parsing.schema import ParsedJob

PROFILE = "Built FastAPI services with PostgreSQL. Also wrote C++ and C# tools, React front ends."


def test_all_skills_matched():
    result = score_skill_fit(ParsedJob(skills=["FastAPI", "PostgreSQL"]), PROFILE)
    assert result.score == 10
    assert "2 of 2" in result.reason


def test_partial_match_lists_missing():
    result = score_skill_fit(ParsedJob(skills=["FastAPI", "Django", "React", "Go"]), PROFILE)
    assert result.score == 5
    assert "missing: Django, Go" in result.reason


def test_no_overlap_scores_zero():
    assert score_skill_fit(ParsedJob(skills=["Rust"]), PROFILE).score == 0


def test_word_boundaries_respected():
    # "C" must not match inside "C++" or "React"; "Go" must not match "Google".
    result = score_skill_fit(ParsedJob(skills=["Go"]), "I worked at Google on search")
    assert result.score == 0


def test_symbol_skills_match():
    assert score_skill_fit(ParsedJob(skills=["C++", "C#"]), PROFILE).score == 10


def test_unknown_when_no_skills_or_profile():
    assert score_skill_fit(ParsedJob(), PROFILE).score == 5
    assert score_skill_fit(ParsedJob(skills=["React"]), "  ").score == 5
