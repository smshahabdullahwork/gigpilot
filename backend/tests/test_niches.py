import pytest

from app.analytics.niches import NICHES, OTHER, niche_for_job, niche_for_skills
from app.parsing.skills import SKILLS


@pytest.mark.parametrize(
    ("skills", "niche"),
    [
        (["FastAPI", "PostgreSQL"], "Backend"),
        (["React", "Tailwind CSS", "Node.js"], "Frontend"),
        (["Python", "LangChain", "RAG"], "AI & ML"),
        (["Flutter"], "Mobile"),
        (["shopify"], "CMS & stores"),
    ],
)
def test_niche_with_most_matching_skills_wins(skills, niche):
    assert niche_for_skills(skills) == niche


def test_ties_go_to_the_more_specific_niche():
    assert niche_for_skills(["Python", "Selenium"]) == "Web scraping"


def test_no_known_skill_is_other():
    assert niche_for_skills([]) == OTHER
    assert niche_for_skills(["Beekeeping"]) == OTHER


def test_title_beats_a_long_skill_list():
    assert niche_for_job("Flutter app developer", ["Python", "SQL", "Redis"]) == "Mobile"


def test_skills_decide_when_the_title_is_vague():
    assert niche_for_job("Developer needed", ["Django"]) == "Backend"
    assert niche_for_job(None, []) == OTHER


def test_niches_only_use_known_skills_and_never_overlap():
    used = [skill for skills in NICHES.values() for skill in skills]
    assert set(used) <= set(SKILLS)
    assert len(used) == len(set(used))
