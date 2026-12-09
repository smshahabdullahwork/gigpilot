"""Pattern rules for scam signals. Each rule is a regex plus the severity and reason shown
to the user; the matched text is kept as evidence."""

import re
from dataclasses import dataclass

from app.redflags.schema import RedFlag, RedFlagReport, Severity


@dataclass(frozen=True)
class Rule:
    code: str
    severity: Severity
    reason: str
    pattern: re.Pattern[str]


def _rule(code: str, severity: Severity, reason: str, pattern: str) -> Rule:
    return Rule(code, severity, reason, re.compile(pattern, re.IGNORECASE))


RULES: list[Rule] = [
    _rule(
        "messaging_app_contact",
        Severity.HIGH,
        "Asks you to move to Telegram or WhatsApp, away from the platform's protections.",
        r"\b(?:telegram|whats\s?app|signal app|wechat|skype id|discord dm)\b",
    ),
    _rule(
        "off_platform_contact",
        Severity.MEDIUM,
        "Wants to talk or pay outside the platform, which voids its payment protection.",
        r"(?:\boutside (?:of )?(?:upwork|fiverr|linkedin|the platform)\b"
        r"|\boff[- ]platform\b|\bpersonal (?:e-?mail|gmail)\b"
        r"|[\w.+-]+@(?:gmail|yahoo|outlook|hotmail|proton(?:mail)?)\.\w+)",
    ),
    _rule(
        "upfront_payment",
        Severity.HIGH,
        "Asks you to pay money first (fees, equipment, deposit, training) before you earn.",
        r"(?:\b(?:registration|training|security|application|onboarding) (?:fee|deposit)\b"
        r"|\byou (?:must|need to|have to|will need to)\b[^.\n]{0,30}\b(?:pay|send|deposit|buy)\b"
        r"|\bpurchase (?:your own )?(?:equipment|software|laptop)\b[^.\n]{0,40}\breimburs)",
    ),
    _rule(
        "unpaid_test",
        Severity.MEDIUM,
        "Wants free work (a test project or sample) before any payment.",
        r"(?:\b(?:unpaid|free) (?:test|trial|sample|task|work|project)\b"
        r"|\bpaid? (?:test|trial) (?:is )?not\b|\bwithout (?:pay|payment|compensation)\b"
        r"|\bcomplete (?:a|the) (?:short |small )?(?:test|sample)[^.\n]{0,30}\bbefore\b)",
    ),
    _rule(
        "crypto_payment",
        Severity.MEDIUM,
        "Payment in cryptocurrency or gift cards, which cannot be reversed or disputed.",
        r"\b(?:bitcoin|btc|usdt|ethereum|crypto(?:currency)?|gift cards?|binance)\b",
    ),
    _rule(
        "sensitive_info_request",
        Severity.HIGH,
        "Asks for identity or banking details before any contract is in place.",
        r"\b(?:passport|national id|id card|ssn|social security|bank (?:account|login|details)"
        r"|credit card|cnic|selfie with)\b",
    ),
    _rule(
        "too_good_to_be_true",
        Severity.MEDIUM,
        "Promises easy money or huge pay for little work, a common bait.",
        r"(?:\beasy money\b|\bno experience (?:needed|required)\b[^.\n]{0,60}\$\s?\d"
        r"|\bearn \$?\d[\d,]*\+? (?:per|a|/) ?(?:day|hour)\b|\bguaranteed (?:income|earnings)\b"
        r"|\bget rich\b|\bpassive income\b)",
    ),
    _rule(
        "urgency_pressure",
        Severity.LOW,
        "Pushes you to act immediately, which scammers use to stop you checking.",
        r"\b(?:urgent(?:ly)?|asap|immediately|right now|today only|limited slots)\b",
    ),
]


def run_rules(text: str) -> RedFlagReport:
    flags = []
    for rule in RULES:
        match = rule.pattern.search(text)
        if match:
            flags.append(
                RedFlag(
                    code=rule.code,
                    severity=rule.severity,
                    reason=rule.reason,
                    evidence=_context(text, match),
                )
            )
    return RedFlagReport(flags=flags)


def _context(text: str, match: re.Match[str], width: int = 40) -> str:
    start, end = max(0, match.start() - width), min(len(text), match.end() + width)
    return " ".join(text[start:end].split())
