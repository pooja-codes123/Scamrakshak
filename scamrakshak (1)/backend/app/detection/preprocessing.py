"""
Unicode-safe text preprocessing and language / context detection for ScamRakshak.
"""

from dataclasses import dataclass
import re
import unicodedata

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_GUJARATI_RE = re.compile(r"[\u0A80-\u0AFF]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_URL_RE = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)

_HINGLISH_MARKERS = {
    "aap", "aapka", "aapki", "aapko", "abhi", "bata", "batao", "bataiye", "bataen",
    "band", "bhej", "bhejo", "bhejiye", "bhai", "dhyan", "hai", "hain", "ho", "hoga",
    "jayega", "jaega", "jaldi", "jeet", "jeete", "jeeta", "kabhi", "karo", "karen",
    "karein", "karna", "khata", "khatam", "kijiye", "kisi", "kripaya", "kripya",
    "maangta", "mat", "milega", "mili", "milte", "nahi", "paane", "paisa", "paise",
    "rakhein", "rupaye", "sham", "turant", "varna", "warna",
}

_EDUCATIONAL_CONTEXT_PATTERNS = [
    re.compile(
        r"\b(never|do\s+not|don't|no\s+need\s+to|avoid)\s+(share|disclose|reveal|give|send|enter|telling)\s+(your\s+|this\s+|an\s+|any\s+)?(otp|pin|upi\s*pin|password|cvv)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bbank(s)?\s+(never|will\s+never|does\s+not|doesn't)\s+(ask|call|request|demand)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(scam\s+alert|fraud\s+awareness|cyber\s*safety|stay\s+safe|how\s+to\s+spot|how\s+scammers|warning\s+signs|beware\s+of|protect\s+yourself|report\s+(at|to)\s+1930|cybercrime\.gov\.in)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(educational|awareness\s+tip|safety\s+tip|example\s+of\s+a\s+scam)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(if\s+not\s+done\s+by\s+you|valid\s+for\s+\d+\s*(min|mins|minutes))\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(otp|pin)\b[^.!?\n]{0,30}\b(kisi\s*ko|kabhi)\s*(mat|nahi|na)\s*(batao|bataen|bataiye|share|dena)\b",
        re.IGNORECASE,
    ),
    re.compile(r"\b(bank|officer)\s+kabhi\s+otp\s+nahi\s+maangta\b", re.IGNORECASE),
    re.compile(r"(ओटीपी|पिन|पासवर्ड)\s*(किसी\s*को|कभी)\s*(न|मत|नहीं)\s*(बताएं|बतायें|साझा|दें|शेयर)"),
    re.compile(r"(बैंक|अधिकारी)\s*कभी\s*(भी\s*)?(ओटीपी|पिन|पासवर्ड)\s*नहीं\s*(मांगता|पूछता)"),
    re.compile(r"(जागरूकता|सावधान\s*रहें|साइबर\s*हेल्पलाइन\s*1930)"),
    re.compile(r"(ઓટીપી|પિન|પાસવર્ડ)\s*(કોઈને|ક્યારેય)\s*(ન|નહીં)\s*(આપો|જણાવો|શેર\s*કરો)"),
    re.compile(r"(બેંક)\s*ક્યારેય\s*(ઓટીપી|પિન|પાસવર્ડ)\s*(માગતી\s*નથી|પૂછતી\s*નથી|માંગતી\s*નથી)"),
    re.compile(r"(જાગૃતિ|સાવધાન\s*રહો|સાયબર\s*હેલ્પલાઇન\s*1930)"),
]


@dataclass(frozen=True)
class PreprocessedMessage:
    """Normalized representation preserving original text for exact highlighting."""

    original_text: str
    normalized_text: str
    lowercase_text: str
    detected_language: str
    response_language: str
    urls_found: list[str]
    is_educational_context: bool
    educational_matches: list[str]


def detect_script_language(text: str) -> str:
    devanagari_count = len(_DEVANAGARI_RE.findall(text))
    gujarati_count = len(_GUJARATI_RE.findall(text))
    latin_count = len(_LATIN_RE.findall(text))

    if devanagari_count >= 3 and devanagari_count >= gujarati_count:
        return "hi"
    if gujarati_count >= 3 and gujarati_count > devanagari_count:
        return "gu"
    if devanagari_count > 0 and latin_count == 0:
        return "hi"
    if gujarati_count > 0 and latin_count == 0:
        return "gu"

    tokens = set(re.findall(r"[a-z]+", text.lower()))
    if len(tokens & _HINGLISH_MARKERS) >= 2:
        return "hinglish"
    return "en"


def detect_educational_context(text: str) -> tuple[bool, list[str]]:
    matches: list[str] = []
    for pattern in _EDUCATIONAL_CONTEXT_PATTERNS:
        found = pattern.search(text)
        if found:
            matches.append(text[found.start() : found.end()])
    return bool(matches), matches


def preprocess_message(text: str, requested_language: str = "auto") -> PreprocessedMessage:
    cleaned = text.strip()
    normalized = unicodedata.normalize("NFC", cleaned)
    lowercase = normalized.lower()

    detected_lang = detect_script_language(normalized)
    req_lang = (requested_language or "auto").strip().lower()

    if req_lang in {"en", "hi", "gu"}:
        response_lang = req_lang
    elif detected_lang in {"hi", "gu"}:
        response_lang = detected_lang
    else:
        response_lang = "en"

    urls = _URL_RE.findall(normalized)
    is_edu, edu_matches = detect_educational_context(normalized)

    return PreprocessedMessage(
        original_text=normalized,
        normalized_text=normalized,
        lowercase_text=lowercase,
        detected_language=detected_lang,
        response_language=response_lang,
        urls_found=urls,
        is_educational_context=is_edu,
        educational_matches=edu_matches,
    )