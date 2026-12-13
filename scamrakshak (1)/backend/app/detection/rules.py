"""
Context-aware, multilingual rule-based fraud detection engine for ScamRakshak.
"""

from dataclasses import dataclass
import re

from app.detection.preprocessing import PreprocessedMessage


@dataclass(frozen=True)
class RuleMatch:
    rule_id: str
    category: str
    severity: str
    weight: int
    phrase: str
    title_key: str
    description_key: str
    phrase_reason_key: str


@dataclass(frozen=True)
class _RuleSpec:
    rule_id: str
    category: str
    severity: str
    weight: int
    title_key: str
    description_key: str
    phrase_reason_key: str
    patterns: tuple[re.Pattern[str], ...]
    suppress_in_educational_context: bool = False


_RULE_SPECS: tuple[_RuleSpec, ...] = (
    _RuleSpec(
        rule_id="otp_pin_credential_request",
        category="OTP & Account Takeover",
        severity="high",
        weight=35,
        title_key="otp_pin_title",
        description_key="otp_pin_desc",
        phrase_reason_key="otp_pin_phrase",
        suppress_in_educational_context=True,
        patterns=(
            re.compile(
                r"\b(share|send|provide|enter|verify|tell|confirm|give|type|disclose)\b[^.!?\n]{0,35}\b(otp|one[\s-]?time\s*password|upi\s*pin|atm\s*pin|mpin|cvv|password|passcode)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(otp|upi\s*pin|atm\s*pin|mpin|cvv)\b[^.!?\n]{0,25}\b(received|you\s+receive|to\s+receive|to\s+verify|to\s+claim|bata|batao|bataen|bhejo|bhejiye|share|dalen|daalen|daalo|de\s*do)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(apna|apni)?\s*(?:\d+\s*digit\s*)?(otp|pin|upi\s*pin|password|cvv)\s*(bata|batao|bataiye|bataen|bhejo|bhejiye|de\s*do|share\s*karo|share\s*krlo|share\s*kijiye|enter\s*karo|enter\s*krlo)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"(अपना\s*)?(ओटीपी|otp|पिन|यूपीआई\s*पिन|पासवर्ड|सीवीवी)[^।\n]{0,25}(बताएं|बतायें|बताओ|भेजें|भेजो|साझा\s*करें|शेयर\s*करें|डालें|दें)",
                re.IGNORECASE,
            ),
            re.compile(
                r"(તમારો\s*)?(ઓટીપી|otp|પિન|યુપીઆઈ\s*પિન|પાસવર્ડ)[^।\n]{0,25}(આપો|જણાવો|મોકલો|શેર\s*કરો|દાખલ\s*કરો)",
                re.IGNORECASE,
            ),
        ),
    ),
    _RuleSpec(
        rule_id="upi_payment_trap",
        category="UPI & Payment Fraud",
        severity="high",
        weight=34,
        title_key="upi_trap_title",
        description_key="upi_trap_desc",
        phrase_reason_key="upi_trap_phrase",
        suppress_in_educational_context=True,
        patterns=(
            re.compile(
                r"\b(enter|type|put|approve|accept)\b[^.!?\n]{0,35}\b(upi\s*pin|pin|collect\s*request|payment\s*request)\b[^.!?\n]{0,35}\b(receive|get|claim|cashback|refund|prize)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bscan\s+(the\s+|this\s+)?qr(\s*code)?\b[^.!?\n]{0,35}\b(receive|get|claim|cashback|refund|money|amount)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(payment\s*request|collect\s*request)\s*(of)?\s*(rs\.?|inr|₹)?\s*\d+",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(paisa|paise|refund|cashback)\s*(pane|paane|lene|receive\s*karne)\s*(ke\s*liye)?[^.!?\n]{0,35}\b(pin|upi\s*pin|qr)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"(पैसे|रिफंड|कैशबैक)\s*(पाने|लेने|प्राप्त\s*करने)[^।\n]{0,35}(पिन|यूपीआई\s*पिन|क्यूआर|qr)",
                re.IGNORECASE,
            ),
            re.compile(
                r"(પૈસા|રિફંડ|કેશબેક)\s*(મેળવવા|લેવા)[^।\n]{0,35}(પિન|યુપીઆઈ\s*પિન|ક્યુઆર|qr)",
                re.IGNORECASE,
            ),
        ),
    ),
    _RuleSpec(
        rule_id="digital_arrest_impersonation",
        category="Digital Arrest & Impersonation",
        severity="high",
        weight=36,
        title_key="digital_arrest_title",
        description_key="digital_arrest_desc",
        phrase_reason_key="digital_arrest_phrase",
        patterns=(
            re.compile(
                r"\b(digital\s*arrest|arrest\s*warrant|cbi|enforcement\s*directorate|ncb|narcotics|cyber\s*cell|cyber\s*police|customs\s*department|trai)\b[^.!?\n]{0,60}\b(case|parcel|drugs|money\s*laundering|aadhaar|suspended|disconnect|video\s*call|skype|stay\s*on\s*line|legal\s*action|police|digital\s*arrest)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(your\s+(sim|mobile\s*number|aadhaar|parcel|bank\s*account))\b[^.!?\n]{0,40}\b(seized|blocked\s+by\s+(police|trai|customs)|illegal\s+parcel|money\s+laundering)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"(डिजिटल\s*अरेस्ट|गिरफ्तारी\s*वारंट|सीबीआई|पुलिस\s*केस|पार्सल\s*(?:जब्त|ज़ब्त)|मनी\s*लॉन्ड्रिंग)"
            ),
            re.compile(
                r"(ડિજિટલ\s*અરેસ્ટ|ધરપકડ\s*વોરંટ|સીબીઆઈ|પોલીસ\s*કેસ|પાર્સલ\s*જપ્ત)"
            ),
        ),
    ),
    _RuleSpec(
        rule_id="fake_kyc_account_block",
        category="Banking & Fake KYC",
        severity="high",
        weight=30,
        title_key="fake_kyc_title",
        description_key="fake_kyc_desc",
        phrase_reason_key="fake_kyc_phrase",
        suppress_in_educational_context=True,
        patterns=(
            re.compile(
                r"\b(account|kyc|pan\s*card|aadhaar|netbanking|debit\s*card|sim)\b[^.!?\n]{0,40}\b(will\s+be\s+(blocked|suspended|closed|deactivated)|is\s+(blocked|suspended|on\s+hold)|expire\s+today)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(update|complete|re-?verify|verify)\s+(your\s+)?(kyc|pan|aadhaar|bank\s*details)\s*(immediately|urgently|today|now|within\s+\d+\s*(hours?|hrs?|minutes?))?\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(aapka\s+)?(bank\s*)?(khata|account|kyc|sim)\s*(aaj\s*)?(band\s*ho\s*jayega|block\s*ho\s*jayega|suspend\s*ho\s*jayega|update\s*karo|update\s*krlo|update\s*kijiye)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"(आपका\s*)?(बैंक\s*)?(खाता|अकाउंट|केवाईसी|kyc|सिम)[^।\n]{0,25}(बंद\s*हो\s*जाएगा|ब्लॉक\s*हो\s*जाएगा|अपडेट\s*करें)",
                re.IGNORECASE,
            ),
            re.compile(
                r"(તમારું\s*)?(બેંક\s*)?(ખાતું|એકાઉન્ટ|કેવાયસી|kyc|સિમ)[^।\n]{0,25}(બંધ\s*થઈ\s*જશે|બ્લોક\s*થઈ\s*જશે|અપડેટ\s*કરો)",
                re.IGNORECASE,
            ),
        ),
    ),
    _RuleSpec(
        rule_id="fake_job_offer",
        category="Fake Job & Task Scam",
        severity="medium",
        weight=32,
        title_key="fake_job_title",
        description_key="fake_job_desc",
        phrase_reason_key="fake_job_phrase",
        patterns=(
            re.compile(
                r"\b(earn|make)\s*(rs\.?|inr|₹)?\s*\d[\d,]*(?:\s*[-to]+\s*(?:rs\.?|inr|₹)?\s*\d[\d,]*)?\s*(per\s*day|daily|weekly)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(part[\s-]?time\s+(online\s+)?(work|job)|work\s+from\s+home)\b[^.!?\n]{0,50}\b(rate\s+products|like\s+videos|youtube\s+likes|telegram|whatsapp\s+manager|daily\s+payout|no\s+experience)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(registration\s+fee|security\s+deposit|training\s+fee)\b[^.!?\n]{0,35}\b(job|offer\s*letter|joining)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"(घर\s*बैठे|पार्ट\s*टाइम\s*जॉब|रोजाना\s*(?:₹?\s*\d+[\d,]*\s*)?कमाएं|રોજ\s*₹?\s*\d+[\d,]*\s*કમાઓ|ઘરે\s*બેઠા\s*કામ)"
            ),
        ),
    ),
    _RuleSpec(
        rule_id="investment_loan_scam",
        category="Investment & Loan Scam",
        severity="medium",
        weight=32,
        title_key="invest_loan_title",
        description_key="invest_loan_desc",
        phrase_reason_key="invest_loan_phrase",
        patterns=(
            re.compile(
                r"\b(guaranteed\s+(returns?|profit)|double\s+your\s+money|100%\s+profit|risk[\s-]?free\s+returns?|vip\s+trading\s+group|crypto\s+signals)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(instant\s+loan|pre[\s-]?approved\s+loan)\b[^.!?\n]{0,45}\b(processing\s+fee|advance\s+fee|no\s+cibil|zero\s+documents|click\s+here)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"(गारंटीड\s*रिटर्न|पैसा\s*डबल|बिना\s*दस्तावेज\s*लोन|ગેરંટીડ\s*વળતર|પૈસા\s*ડબલ)"
            ),
        ),
    ),
    _RuleSpec(
        rule_id="fake_reward_prize",
        category="Fake Prize & Lottery",
        severity="medium",
        weight=32,
        title_key="fake_reward_title",
        description_key="fake_reward_desc",
        phrase_reason_key="fake_reward_phrase",
        patterns=(
            re.compile(
                r"\b(congratulations|you\s+have\s+won|winner\s+of|lucky\s+draw|kbc\s+lottery|scratch\s+card|bumper\s+prize)\b[^.!?\n]{0,50}\b(lakh|crore|rs\.?|inr|₹|claim|prize|reward|processing\s+fee|tax)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(claim\s+your\s+(free\s+)?(prize|reward|gift|bonus|refund))\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(aapne|aap)\s*(kbc\s*)?(lottery|inaam|inam|prize)[^.!?\n]{0,25}(jeeta|jeete)\b",
                re.IGNORECASE,
            ),
            re.compile(r"(लॉटरी\s*जीती|इनाम\s*जीता|બમ્પર\s*ઇનામ|લોટરી\s*જીત્યા)"),
        ),
    ),
    _RuleSpec(
        rule_id="bank_or_gov_impersonation",
        category="Impersonation",
        severity="medium",
        weight=16,
        title_key="impersonation_title",
        description_key="impersonation_desc",
        phrase_reason_key="impersonation_phrase",
        suppress_in_educational_context=True,
        patterns=(
            re.compile(
                r"\b(sbi|hdfc|icici|axis\s*bank|pnb|kotak|rbi|reserve\s*bank|income\s*tax|epfo|npci|electricity\s*board|india\s*post|indane|bharat\s*gas)\b[^.!?\n]{0,45}\b(kyc|verify|blocked|suspended|disconnected|penalty|refund|customs\s*fee|on\s*hold|update|click)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(power|electricity)\s+(will\s+be\s+)?disconnected\s+(tonight|today)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    _RuleSpec(
        rule_id="suspicious_link_or_remote_app",
        category="Phishing Link / Remote Access",
        severity="medium",
        weight=22,
        title_key="suspicious_link_title",
        description_key="suspicious_link_desc",
        phrase_reason_key="suspicious_link_phrase",
        patterns=(
            re.compile(
                r"(https?://)?\b(bit\.ly|tinyurl\.com|t\.co|cutt\.ly|rb\.gy|is\.gd|shorturl\.at)/\S+",
                re.IGNORECASE,
            ),
            re.compile(
                r"(https?://)?\b[a-z0-9-]+(?:kyc|verify|update|refund|claim|secure|login|redelivery)[a-z0-9-]*\.[a-z]{2,}(?:/\S*)?",
                re.IGNORECASE,
            ),
            re.compile(
                r"(https?://)?\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:top|xyz|tk|ml|ga|cf|gq|click|icu|buzz|work)(?:/\S*)?",
                re.IGNORECASE,
            ),
            re.compile(r"\bxn--[a-z0-9-]+(?:\.[a-z0-9-]+)+", re.IGNORECASE),
            re.compile(
                r"https?://\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?(?:/\S*)?",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(install|download)\b[^.!?\n]{0,30}\b(anydesk|teamviewer|quicksupport|rustdesk|\.apk)\b",
                re.IGNORECASE,
            ),
        ),
    ),
    _RuleSpec(
        rule_id="urgency_pressure_language",
        category="Urgency & Social Engineering",
        severity="low",
        weight=12,
        title_key="urgency_title",
        description_key="urgency_desc",
        phrase_reason_key="urgency_phrase",
        suppress_in_educational_context=True,
        patterns=(
            re.compile(
                r"\b(immediately|urgent|act\s+now|within\s+\d+\s*(hours?|hrs?|minutes?)|last\s+warning|final\s+notice|will\s+be\s+blocked\s+today|expire\s+today)\b",
                re.IGNORECASE,
            ),
            re.compile(r"\b(turant|abhi\s+ke\s+abhi|jaldi\s+karo|aaj\s+hi)\b", re.IGNORECASE),
            re.compile(r"(तुरंत|फौरन|आज\s*ही|अंतिम\s*चेतावनी|ફક્ત\s*આજે|તરત\s*જ|હમણાં\s*જ|તાત્કાલિક)"),
        ),
    ),
)

_EDUCATIONAL_SAFE_WINDOW = re.compile(
    r"\b(never|don't|do\s+not|no\s+need\s+to|not\s+required\s+to|avoid\s+(?:sharing|sending|giving|clicking|entering|disclosing|paying)|beware\s+of|warning\s+signs?|fraud\s+warning|example\s+of|not\s+ask|scam\s+alert|mat\s+(?:batao|bhejo|do)|nahi\s+maangta)\b|कभी\s*नहीं|मत\s*बता|નહીં|ન\s*આપો|ન\s*જણાવો|જરૂર\s*નથી",
    re.IGNORECASE,
)


def _is_suppressed_by_context(
    spec: _RuleSpec, pre: PreprocessedMessage, start: int, end: int
) -> bool:
    if not spec.suppress_in_educational_context:
        return False
    window_start = max(0, start - 65)
    window_end = min(len(pre.original_text), end + 35)
    surrounding = pre.original_text[window_start:window_end]
    if _EDUCATIONAL_SAFE_WINDOW.search(surrounding):
        return True
    if pre.is_educational_context and not pre.urls_found:
        return True
    return False


def run_rule_engine(pre: PreprocessedMessage) -> list[RuleMatch]:
    matches: list[RuleMatch] = []
    for spec in _RULE_SPECS:
        best_span: tuple[int, int] | None = None
        for pattern in spec.patterns:
            found = pattern.search(pre.original_text)
            if not found:
                continue
            start, end = found.start(), found.end()
            if _is_suppressed_by_context(spec, pre, start, end):
                continue
            if pre.original_text[start:end].strip():
                best_span = (start, end)
                break
        if best_span is not None:
            s, e = best_span
            matches.append(
                RuleMatch(
                    rule_id=spec.rule_id,
                    category=spec.category,
                    severity=spec.severity,
                    weight=spec.weight,
                    phrase=pre.original_text[s:e].strip(),
                    title_key=spec.title_key,
                    description_key=spec.description_key,
                    phrase_reason_key=spec.phrase_reason_key,
                )
            )
    return matches