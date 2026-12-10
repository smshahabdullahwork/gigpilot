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


def cliche_score(text: str) -> int:
    """10 for a clean draft, minus 3 per stock phrase, never below 0."""
    return max(0, 10 - 3 * len(find_cliches(text)))
