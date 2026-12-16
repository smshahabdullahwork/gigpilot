"""Group jobs into a handful of niches so reply rates are comparable.

Built on the parser's skill vocabulary: the niche with the most matching skills wins."""

from app.parsing.skills import canonical_skill, extract_skills

OTHER = "Other"

# Order breaks ties: the more specific niche comes first.
NICHES: dict[str, frozenset[str]] = {
    "AI & ML": frozenset(
        {
            "Machine Learning",
            "Deep Learning",
            "PyTorch",
            "TensorFlow",
            "LLM",
            "OpenAI API",
            "LangChain",
            "LangGraph",
            "RAG",
        }
    ),
    "Web scraping": frozenset({"Web Scraping", "Selenium", "Playwright"}),
    "Mobile": frozenset({"Flutter", "React Native", "Swift", "Kotlin"}),
    "CMS & stores": frozenset({"WordPress", "Shopify"}),
    "DevOps": frozenset({"AWS", "GCP", "Azure", "Docker", "Kubernetes", "Terraform", "CI/CD"}),
    "Data": frozenset({"Pandas", "NumPy", "Data Analysis", "Power BI", "Excel"}),
    "Design": frozenset({"Figma", "UI/UX Design", "Graphic Design", "Logo Design"}),
    "Marketing": frozenset({"SEO", "Copywriting"}),
    "Frontend": frozenset(
        {
            "JavaScript",
            "TypeScript",
            "React",
            "Next.js",
            "Vue.js",
            "Angular",
            "Tailwind CSS",
            "HTML",
            "CSS",
        }
    ),
    "Backend": frozenset(
        {
            "Python",
            "Django",
            "Flask",
            "FastAPI",
            "Node.js",
            "Express",
            "PHP",
            "Laravel",
            "Java",
            "Spring Boot",
            "C#",
            ".NET",
            "Go",
            "Rust",
            "Ruby on Rails",
            "SQL",
            "PostgreSQL",
            "MySQL",
            "MongoDB",
            "Redis",
            "REST API",
            "GraphQL",
        }
    ),
}


def niche_for_skills(skills: list[str]) -> str:
    names = {canonical_skill(s) for s in skills}
    best = max(NICHES, key=lambda niche: len(NICHES[niche] & names))
    return best if NICHES[best] & names else OTHER


def niche_for_job(title: str | None, skills: list[str]) -> str:
    """The title says what the job is about, so it decides; the skill list is the fallback."""
    from_title = niche_for_skills(extract_skills(title or ""))
    return from_title if from_title != OTHER else niche_for_skills(skills)
