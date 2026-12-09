"""Second opinion from the LLM for scam signs the patterns cannot express."""

from app.llm import LLMClient
from app.parsing.llm import MAX_PROMPT_CHARS, ParseError, extract_json
from app.redflags.schema import RedFlag, Severity

SYSTEM_PROMPT = """You review freelance job postings for scam signals.
Reply with ONE JSON object: {"flags": [{"code": "snake_case_id", "severity": "low|medium|high",
"reason": "one sentence for the freelancer", "evidence": "short quote from the posting"}]}
Look for: moving to Telegram/WhatsApp or off-platform, paying first (fees, equipment, checks),
unpaid test work, crypto or gift cards, requests for ID or bank details, pay far above the
work, vague employer with urgency, impersonating a known company.
Only report what the text supports. Reply {"flags": []} when it looks normal."""


def llm_flags(text: str, client: LLMClient) -> list[RedFlag]:
    """Flags the model found. Raises ParseError if its reply is unusable."""
    body = text if len(text) <= MAX_PROMPT_CHARS else text[:MAX_PROMPT_CHARS]
    reply = client.complete(f"Job posting:\n<<<\n{body}\n>>>", system=SYSTEM_PROMPT)
    items = extract_json(reply.text).get("flags")
    if not isinstance(items, list):
        raise ParseError("LLM reply has no flags list")
    flags = []
    for item in items:
        if not isinstance(item, dict) or not item.get("code") or not item.get("reason"):
            continue
        try:
            severity = Severity(str(item.get("severity", "")).lower())
        except ValueError:
            severity = Severity.MEDIUM
        flags.append(
            RedFlag(
                code=str(item["code"]).strip().lower().replace(" ", "_")[:60],
                severity=severity,
                reason=str(item["reason"]).strip(),
                evidence=str(item.get("evidence") or "").strip()[:200],
                source="llm",
            )
        )
    return flags
