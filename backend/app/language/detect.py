import re
from enum import StrEnum


class Language(StrEnum):
    ENGLISH = "english"
    URDU = "urdu"  # Urdu script
    ROMAN_URDU = "roman_urdu"  # Urdu written in Latin letters


_ARABIC_SCRIPT = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
_WORD = re.compile(r"[a-z']+")

# Common Roman Urdu words that are not English words (so "to", "me", "hai" style clashes are
# kept out: "to", "me", "in", "or" would fire on plain English).
ROMAN_URDU_WORDS = frozenset(
    "hai hain hoon hun ho tha thi the kya kyun kyu kaise kaisay nahi nahin nhi mujhe mujh mera "
    "meri mere hamara hamari hamare aap apka apki apke tum tumhara hum ye yeh wo woh ko ka ki "
    "ke se par per aur ya lekin magar agar to bhi sirf bohat bahut buhat acha achha accha theek "
    "thik chahiye chahta chahti chahiye karna karni karo karen kar karna kiya kam kaam banana "
    "banani banwana website dena dein do diya lena lein chahye zaroorat zarurat wala wali wale "
    "mein main jaldi abhi baad pehle sath saath liye liay lie kitna kitne kitni paisay paise "
    "rupay hoga hogi honge sakta sakte sakti sakta mil milega jawab batao batain bataye".split()
)
_AMBIGUOUS = frozenset({"to", "the", "me", "main", "do", "dena", "per", "par", "kar", "lie"})
MIN_ROMAN_HITS = 2
MIN_ROMAN_SHARE = 0.18


def detect_language(text: str) -> Language:
    """Urdu script, Roman Urdu or English. Empty or unclear text counts as English."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return Language.ENGLISH
    arabic = len(_ARABIC_SCRIPT.findall(text))
    if arabic / len(letters) > 0.3:
        return Language.URDU
    words = _WORD.findall(text.lower())
    strong = [w for w in words if w in ROMAN_URDU_WORDS and w not in _AMBIGUOUS]
    if len(strong) >= MIN_ROMAN_HITS and len(strong) / max(len(words), 1) >= MIN_ROMAN_SHARE:
        return Language.ROMAN_URDU
    return Language.ENGLISH
