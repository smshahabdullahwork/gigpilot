import pytest

from app.parsing.skills import canonical_skill, extract_skills


def test_extract_skills_uses_canonical_names_in_vocab_order():
    text = "Need a reactjs + node js dev, postgres DB, deploy with docker on AWS"
    assert extract_skills(text) == ["React", "Node.js", "PostgreSQL", "AWS", "Docker"]


@pytest.mark.parametrize(
    ("text", "skill"),
    [
        ("Senior C# engineer", "C#"),
        ("Modern C++ codebase", "C++"),
        ("ASP.NET Core API", ".NET"),
        ("Build in Go with gRPC", "Go"),
        ("Next.js 15 app router", "Next.js"),
        ("RESTful API design", "REST API"),
        ("Scrape product data from 3 sites", None),
        ("web scraping with Playwright", "Web Scraping"),
    ],
)
def test_extract_skills_handles_symbols_and_aliases(text, skill):
    found = extract_skills(text)
    if skill is None:
        assert "Web Scraping" not in found
    else:
        assert skill in found


@pytest.mark.parametrize(
    "text",
    [
        "Let's go over the plan and rest a bit",
        "We use node-based pricing in our ml-free product",
        "Prefer someone who can help with C",
    ],
)
def test_extract_skills_avoids_false_positives(text):
    assert extract_skills(text) == []


def test_canonical_skill_maps_known_aliases():
    assert canonical_skill(" postgres ") == "PostgreSQL"
    assert canonical_skill("REACT") == "React"
    assert canonical_skill("k8s") == "Kubernetes"
    assert canonical_skill("Airtable") == "Airtable"
