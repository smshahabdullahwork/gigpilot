import re
from collections import Counter

from app.parsing.skills import extract_skills
from app.proposals.schema import ProposalDraft

CLICHES = (
    "i am writing to apply",
    "i'm writing to apply",
    "dear sir",
    "dear hiring manager",
    "i am a perfect fit",
    "i'm a perfect fit",
    "perfect fit for",
    "hard-working",
    "hardworking",
    "team player",
    "passionate about",
    "highly motivated",
    "best regards",
    "look forward to hearing",
    "i have x years",
    "results-driven",
    "go the extra mile",
    "think outside the box",
    "i am confident that",
    "at your earliest convenience",
)


def find_cliches(text: str) -> list[str]:
    """Stock proposal phrases found in the text, in the order of the CLICHES list."""
    lowered = text.lower().replace("’", "'")
    return [phrase for phrase in CLICHES if phrase in lowered]


_STOPWORDS = frozenset(
    "about above after again also another because before being between build could doing "
    "every first great having looking might need needs should their there these things those "
    "through under until using want wanted which while will with within would write years "
    "your experience project work working please must have that this from they them".split()
)
MAX_TERMS = 8


def job_terms(title: str | None, raw_text: str) -> list[str]:
    """Words that make this job its own: known skills first, then its most repeated long words."""
    text = f"{title or ''}\n{raw_text}"
    terms = [s.lower() for s in extract_skills(text)]
    words = re.findall(r"[a-z][a-z+#.-]{4,}", text.lower())
    counts = Counter(w.strip(".-") for w in words if w not in _STOPWORDS)
    for word, _ in counts.most_common():
        if word not in terms:
            terms.append(word)
    return terms[:MAX_TERMS]


def relevance_score(text: str, terms: list[str]) -> int:
    """How many of the job's terms the draft mentions; hitting 5 of them is a full score."""
    if not terms:
        return 10
    lowered = text.lower()
    hits = sum(1 for t in terms if t in lowered)
    return min(10, round(10 * hits / min(len(terms), 5)))


def specificity_score(draft: ProposalDraft, terms: list[str]) -> int:
    """Rewards a hook that names something from the job, concrete proof, a real plan and a
    question that is actually a question."""
    score = 0
    if any(t in draft.hook.lower() for t in terms):
        score += 4
    if re.search(r"\d", draft.proof) or sum(t in draft.proof.lower() for t in terms) >= 1:
        score += 2
    if len(re.findall(r"[.;\n]|\d\)", draft.plan)) >= 2 or len(draft.plan.split()) >= 20:
        score += 2
    if draft.question.strip().endswith("?") and len(draft.question.split()) >= 6:
        score += 2
    return score


def word_count(text: str) -> int:
    return len(text.split())


def length_score(text: str, max_words: int) -> int:
    """10 up to the limit, -1 per 5% over it. Drafts under 35% of the limit lose points too."""
    words = word_count(text)
    if words > max_words:
        over = (words - max_words) / max_words
        return max(0, 10 - round(over * 20))
    if words < max_words * 0.35:
        return max(0, round(10 * words / (max_words * 0.35)))
    return 10


def cliche_score(text: str) -> int:
    """10 for a clean draft, minus 3 per stock phrase, never below 0."""
    return max(0, 10 - 3 * len(find_cliches(text)))
