"""Match skills from a known vocabulary so the same skill always gets the same name.

The LLM finds skills this list misses; this pass keeps common ones consistent and free.
"""

import re

# canonical name -> extra spellings people use in postings
SKILLS: dict[str, tuple[str, ...]] = {
    "Python": (),
    "Django": (),
    "Flask": (),
    "FastAPI": ("fast api",),
    "JavaScript": ("JS",),
    "TypeScript": ("TS",),
    "React": ("react.js", "reactjs"),
    "Next.js": ("nextjs", "next js"),
    "Vue.js": ("Vue", "vuejs"),
    "Angular": (),
    "Node.js": ("Node", "nodejs", "node js"),
    "Express": ("express.js", "expressjs"),
    "PHP": (),
    "Laravel": (),
    "WordPress": ("WP",),
    "Shopify": (),
    "Java": (),
    "Spring Boot": (),
    "C#": ("c sharp",),
    ".NET": ("dotnet", "asp.net"),
    "C++": ("cpp",),
    "Go": ("golang",),
    "Rust": (),
    "Ruby on Rails": ("Rails", "RoR"),
    "Flutter": (),
    "React Native": (),
    "Swift": (),
    "Kotlin": (),
    "SQL": (),
    "PostgreSQL": ("postgres",),
    "MySQL": (),
    "MongoDB": ("mongo",),
    "Redis": (),
    "AWS": ("amazon web services",),
    "GCP": ("google cloud",),
    "Azure": (),
    "Docker": (),
    "Kubernetes": ("k8s",),
    "Terraform": (),
    "CI/CD": (),
    "Git": (),
    "REST API": ("REST", "restful api", "rest apis"),
    "GraphQL": (),
    "Web Scraping": ("scraping", "web scraper", "scraper"),
    "Selenium": (),
    "Playwright": (),
    "Pandas": (),
    "NumPy": (),
    "Machine Learning": ("ML",),
    "Deep Learning": (),
    "PyTorch": (),
    "TensorFlow": (),
    "LLM": ("llms", "large language model", "large language models"),
    "OpenAI API": ("openai", "chatgpt api", "gpt-4"),
    "LangChain": (),
    "LangGraph": (),
    "RAG": ("retrieval augmented generation",),
    "Data Analysis": (),
    "Power BI": (),
    "Excel": (),
    "Tailwind CSS": ("tailwind",),
    "HTML": ("html5",),
    "CSS": ("css3",),
    "Figma": (),
    "UI/UX Design": ("ui/ux", "ux design", "ui design"),
    "Graphic Design": (),
    "Logo Design": (),
    "SEO": (),
    "Copywriting": (),
}

# Short or ambiguous spellings match only as written ("Go" not "go", "REST" not "rest").
_CASE_SENSITIVE = {"Go", "JS", "TS", "WP", "ML", "REST", "Node", "Vue", "Rails", "RoR"}


def _pattern(term: str) -> re.Pattern[str]:
    # \b fails next to symbols like "#", "+" or a leading ".", so use look-arounds instead.
    flags = 0 if term in _CASE_SENSITIVE else re.IGNORECASE
    return re.compile(rf"(?<![\w.#+]){re.escape(term)}(?![\w#+])", flags)


_MATCHERS: list[tuple[str, list[re.Pattern[str]]]] = [
    (name, [_pattern(t) for t in (name, *aliases)]) for name, aliases in SKILLS.items()
]


def extract_skills(text: str) -> list[str]:
    """Known skills mentioned in the text, in vocabulary order, without duplicates."""
    return [name for name, patterns in _MATCHERS if any(p.search(text) for p in patterns)]


def canonical_skill(name: str) -> str:
    """Map a free-form skill (say from the LLM) onto the vocabulary name when there is one."""
    cleaned = name.strip()
    lowered = cleaned.lower()
    for canonical, aliases in SKILLS.items():
        if lowered == canonical.lower() or lowered in (a.lower() for a in aliases):
            return canonical
    return cleaned
