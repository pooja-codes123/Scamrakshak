"""
Explainable, multilingual (EN / HI / GU) output builder for ScamRakshak.
"""

from typing import Optional

from app.detection.ml_classifier import MLPrediction
from app.detection.preprocessing import PreprocessedMessage
from app.detection.risk_engine import RiskAssessment
from app.detection.rules import RuleMatch
from app.schemas.responses import DetectedIndicator, HighlightedPhrase, ScanExplanation

_INDICATOR_COPY: dict[str, dict[str, str]] = {
    "en": {
        "otp_pin_title": "Requests OTP, PIN, or secret credentials",
        "otp_pin_desc": "Legitimate banks and government agencies never ask you to share an OTP, UPI PIN, ATM PIN, or password.",
        "otp_pin_phrase": "Asking for an OTP, PIN, or password is a strong sign of account takeover fraud.",
        "upi_trap_title": "Suspicious UPI payment or QR receive trap",
        "upi_trap_desc": "You never need to enter a UPI PIN or scan a QR code to receive money or a refund.",
        "upi_trap_phrase": "Entering a UPI PIN or scanning a QR code approves sending money, not receiving it.",
        "digital_arrest_title": "Fake police / digital arrest or legal threat",
        "digital_arrest_desc": "Indian law enforcement agencies never conduct 'digital arrests' or demand money over video calls or messages.",
        "digital_arrest_phrase": "Fear-based impersonation of police, CBI, TRAI, or customs is a common digital arrest scam.",
        "fake_kyc_title": "Fake KYC or urgent account blocking threat",
        "fake_kyc_desc": "Scammers threaten immediate bank, PAN, or SIM suspension to push you into clicking fake links.",
        "fake_kyc_phrase": "Threatening sudden account or KYC suspension is a classic banking phishing tactic.",
        "fake_job_title": "Unrealistic part-time job or daily income offer",
        "fake_job_desc": "Task-rating or high daily-income work-from-home offers often ask for deposits after initial small payouts.",
        "fake_job_phrase": "Promises of high daily pay for simple online tasks are typical of task-based job scams.",
        "invest_loan_title": "Guaranteed returns or suspicious instant loan offer",
        "invest_loan_desc": "No legitimate investment guarantees risk-free or doubled returns, and real lenders do not demand upfront fees via chat.",
        "invest_loan_phrase": "Guaranteed profit or zero-document advance-fee loan claims indicate financial fraud.",
        "fake_reward_title": "Unexpected prize, lottery, or reward claim",
        "fake_reward_desc": "Unsolicited lottery or bumper prize claims are used to collect fake fees or steal personal details.",
        "fake_reward_phrase": "Unsolicited prize or lottery claims are common lures for advance-fee scams.",
        "impersonation_title": "Possible bank or public institution impersonation",
        "impersonation_desc": "The message references a trusted bank or government service alongside an urgent action request.",
        "impersonation_phrase": "Impersonating trusted banks or government bodies builds false urgency and trust.",
        "suspicious_link_title": "Suspicious link or remote-access app request",
        "suspicious_link_desc": "Contains a shortened URL, lookalike verification link, raw IP link, or asks to install remote-control apps.",
        "suspicious_link_phrase": "Shortened links, lookalike domains, or remote-access apps can compromise your device or credentials.",
        "urgency_title": "High-pressure urgency language",
        "urgency_desc": "Creates artificial time pressure so you act before verifying through official channels.",
        "urgency_phrase": "Urgent deadlines are used to rush you into acting without checking.",
    },
    "hi": {
        "otp_pin_title": "ओटीपी (OTP), पिन या पासवर्ड मांगा जा रहा है",
        "otp_pin_desc": "कोई भी असली बैंक या सरकारी संस्था आपसे कभी ओटीपी, यूपीआई पिन या पासवर्ड नहीं मांगती।",
        "otp_pin_phrase": "ओटीपी, पिन या पासवर्ड मांगना खाते से पैसे निकालने की धोखाधड़ी का बड़ा संकेत है।",
        "upi_trap_title": "संदिग्ध यूपीआई (UPI) पेमेंट या क्यूआर कोड जाल",
        "upi_trap_desc": "पैसे या रिफंड पाने के लिए कभी भी यूपीआई पिन डालने या क्यूआर कोड स्कैन करने की जरूरत नहीं होती।",
        "upi_trap_phrase": "यूपीआई पिन डालने से पैसे खाते से कटते हैं, मिलते नहीं हैं।",
        "digital_arrest_title": "नकली पुलिस / डिजिटल अरेस्ट की धमकी",
        "digital_arrest_desc": "असली पुलिस, सीबीआई या कोई भी जांच एजेंसी वीडियो कॉल या मैसेज पर 'डिजिटल अरेस्ट' नहीं करती।",
        "digital_arrest_phrase": "पुलिस, सीबीआई या कस्टम्स के नाम से डराना डिजिटल अरेस्ट स्कैम का तरीका है।",
        "fake_kyc_title": "नकली केवाईसी (KYC) या खाता बंद होने की धमकी",
        "fake_kyc_desc": "ठग खाता या सिम बंद होने का डर दिखाकर नकली लिंक पर क्लिक करवाते हैं।",
        "fake_kyc_phrase": "खाता या केवाईसी तुरंत बंद होने की धमकी देना आम बैंकिंग फ़िशिंग तरीका है।",
        "fake_job_title": "घर बैठे भारी कमाई का संदिग्ध जॉब ऑफर",
        "fake_job_desc": "सरल ऑनलाइन टास्क के बदले रोजाना हजारों रुपये देने वाले ऑफर अक्सर बाद में पैसे जमा करने को कहते हैं।",
        "fake_job_phrase": "बिना अनुभव के रोजाना बड़ी कमाई का वादा फर्जी जॉब स्कैम हो सकता है।",
        "invest_loan_title": "गारंटीड रिटर्न या संदिग्ध तुरंत लोन ऑफर",
        "invest_loan_desc": "कोई भी वैध निवेश बिना जोखिम के पैसा दोगुना करने की गारंटी नहीं देता।",
        "invest_loan_phrase": "गारंटीड मुनाफे या बिना दस्तावेज लोन के नाम पर एडवांस फीस मांगना धोखाधड़ी है।",
        "fake_reward_title": "अनचाहा इनाम या लॉटरी जीतने का दावा",
        "fake_reward_desc": "बिना भाग लिए लॉटरी या बंपर इनाम मिलने का संदेश अक्सर प्रोसेसिंग फीस ठगने के लिए होता है।",
        "fake_reward_phrase": "अनचाहे इनाम या लॉटरी का लालच देकर ठगी की जाती है।",
        "impersonation_title": "बैंक या सरकारी संस्था का नाम इस्तेमाल होने का संदेह",
        "impersonation_desc": "संदेश में किसी भरोसेमंद बैंक या सरकारी सेवा का नाम लेकर तुरंत कार्रवाई करने को कहा गया है।",
        "impersonation_phrase": "भरोसेमंद बैंक या संस्था का नाम लेकर डराना धोखाधड़ी का आम तरीका है।",
        "suspicious_link_title": "संदिग्ध लिंक या रिमोट-एक्सेस ऐप का अनुरोध",
        "suspicious_link_desc": "संदेश में छोटा किया गया लिंक, संदिग्ध डोमेन या स्क्रीन-शेयरिंग ऐप इंस्टॉल करने को कहा गया है।",
        "suspicious_link_phrase": "संदिग्ध लिंक या रिमोट-एक्सेस ऐप आपके फोन और बैंक खाते को खतरे में डाल सकते हैं।",
        "urgency_title": "जल्दबाजी और दबाव बनाने वाली भाषा",
        "urgency_desc": "तुरंत कदम उठाने का दबाव बनाया जा रहा है ताकि आप आधिकारिक जांच न कर पाएं।",
        "urgency_phrase": "तुरंत कार्रवाई करने की समय-सीमा घबराहट पैदा करने के लिए दी जाती है।",
    },
    "gu": {
        "otp_pin_title": "ઓટીપી (OTP), પિન અથવા પાસવર્ડ માંગવામાં આવ્યો છે",
        "otp_pin_desc": "કોઈ પણ સાચી બેંક કે સરકારી સંસ્થા ક્યારેય તમારો ઓટીપી, યુપીઆઈ પિન કે પાસવર્ડ માંગતી નથી.",
        "otp_pin_phrase": "ઓટીપી, પિન કે પાસવર્ડ માંગવો એ ખાતામાંથી પૈસા ઉપાડવાની છેતરપિંડીનું મોટું લક્ષણ છે.",
        "upi_trap_title": "શંકાસ્પદ યુપીઆઈ (UPI) પેમેન્ટ અથવા QR કોડ જાળ",
        "upi_trap_desc": "પૈસા કે રિફંડ મેળવવા માટે ક્યારેય યુપીઆઈ પિન નાખવો કે QR કોડ સ્કેન કરવો પડતો નથી.",
        "upi_trap_phrase": "યુપીઆઈ પિન દાખલ કરવાથી પૈસા કપાય છે, ખાતામાં આવતા નથી.",
        "digital_arrest_title": "નકલી પોલીસ / ડિજિટલ અરેસ્ટની ધમકી",
        "digital_arrest_desc": "સાચી પોલીસ કે સીબીઆઈ ક્યારેય વીડિયો કોલ કે મેસેજ પર 'ડિજિટલ અરેસ્ટ' કરતી નથી.",
        "digital_arrest_phrase": "પોલીસ કે સીબીઆઈના નામે ડરાવવું એ ડિજિટલ અરેસ્ટ કૌભાંડની રીત છે.",
        "fake_kyc_title": "નકલી કેવાયસી (KYC) અથવા ખાતું બંધ થવાની ધમકી",
        "fake_kyc_desc": "ઠગ ખાતું કે સિમ બંધ થવાનો ડર બતાવી નકલી લિંક પર ક્લિક કરાવે છે.",
        "fake_kyc_phrase": "ખાતું કે કેવાયસી તરત બંધ થવાની ધમકી આપવી એ બેંકિંગ ફિશિંગની રીત છે.",
        "fake_job_title": "ઘરે બેઠા મોટી કમાણીની શંકાસ્પદ નોકરીની ઓફર",
        "fake_job_desc": "સરળ ઓનલાઇન કામના બદલામાં રોજની મોટી રકમની ઓફર ઘણીવાર પછી પૈસા જમા કરવા કહે છે.",
        "fake_job_phrase": "અનુભવ વગર રોજની મોટી કમાણીનો વાયદો નકલી જોબ સ્કેમ હોઈ શકે છે.",
        "invest_loan_title": "ગેરંટીડ વળતર અથવા શંકાસ્પદ તાત્કાલિક લોન ઓફર",
        "invest_loan_desc": "કોઈ પણ કાયદેસરનું રોકાણ જોખમ વગર પૈસા ડબલ કરવાની ગેરંટી આપતું નથી.",
        "invest_loan_phrase": "ગેરંટીડ નફો કે એડવાન્સ ફી વાળી લોન છેતરપિંડીની નિશાની છે.",
        "fake_reward_title": "અણધાર્યું ઇનામ કે લોટરી જીતવાનો દાવો",
        "fake_reward_desc": "લોટરી કે બમ્પર ઇનામનો સંદેશ મોટે ભાગે પ્રોસેસિંગ ફી વસૂલવા માટે હોય છે.",
        "fake_reward_phrase": "અણધાર્યા ઇનામ કે લોટરીની લાલચ આપીને છેતરપિંડી કરવામાં આવે છે.",
        "impersonation_title": "બેંક કે સરકારી સંસ્થાના નામે ખોટી ઓળખની શંકા",
        "impersonation_desc": "સંદેશમાં વિશ્વાસપાત્ર બેંક કે સરકારી સંસ્થાનું નામ આપી તરત પગલાં લેવાનું કહેવાયું છે.",
        "impersonation_phrase": "જાણીતી બેંક કે સંસ્થાનું નામ વાપરીને ખોટો વિશ્વાસ અને ઉતાવળ ઊભી કરાય છે.",
        "suspicious_link_title": "શંકાસ્પદ લિંક અથવા રિમોટ-એક્સેસ એપની વિનંતી",
        "suspicious_link_desc": "સંદેશમાં શોર્ટ લિંક, શંકાસ્પદ વેબસાઇટ અથવા સ્ક્રીન-શેરિંગ એપ ઇન્સ્ટોલ કરવાનું કહેવાયું છે.",
        "suspicious_link_phrase": "શંકાસ્પદ લિંક કે રિમોટ-એક્સેસ એપ તમારા ફોન અને બેંક ખાતા માટે જોખમી છે.",
        "urgency_title": "તાત્કાલિક અને દબાણયુક્ત ભાષા",
        "urgency_desc": "તમે સત્તાવાર રીતે ખાતરી ન કરી શકો તે માટે કૃત્રિમ ઉતાવળ ઊભી કરવામાં આવી છે.",
        "urgency_phrase": "તરત જ પગલાં લેવાની સમયમર્યાદા ગભરાટ ફેલાવવા માટે વપરાય છે.",
    },
}

_SUMMARY_COPY: dict[str, dict[str, str]] = {
    "en": {
        "high": "High risk: Multiple strong scam warning signs were detected in this message.",
        "medium": "Medium risk: This message shows suspicious traits and should be verified independently.",
        "low": "Low risk: No strong automated scam triggers were detected, though caution is still advised.",
        "educational": "Low risk: This appears to be a scam-awareness or safety warning rather than an active fraud request.",
        "cls_high": "High-risk scam indicators",
        "cls_medium": "Suspicious — verify carefully",
        "cls_low": "No strong scam indicators",
        "cat_clean": "No Scam Pattern Detected",
        "cat_educational": "Awareness / Safety Guidance",
        "ml_skipped_non_latin": "ML classifier was skipped for Hindi/Gujarati script (model is English-only); multilingual fraud rules handled detection.",
        "ml_skipped_hinglish": "English-only ML classifier was skipped for Romanized Hinglish text; Hinglish fraud rules handled detection.",
        "ml_unavailable": "ML text classifier was unavailable; assessment is based solely on deterministic fraud-detection rules.",
        "limitations": (
            "This score is an indicative risk assessment, not a guaranteed proof of fraud or safety. "
            "ML classification applies only to English text; Hindi, Gujarati, and Hinglish rely on rule-based detection."
        ),
    },
    "hi": {
        "high": "उच्च जोखिम: इस संदेश में ऑनलाइन धोखाधड़ी के कई गंभीर संकेत मिले हैं।",
        "medium": "मध्यम जोखिम: इस संदेश में कुछ संदिग्ध संकेत हैं; आगे बढ़ने से पहले आधिकारिक जांच करें।",
        "low": "कम जोखिम: इसमें धोखाधड़ी के कोई बड़े संकेत नहीं मिले, फिर भी सतर्क रहें।",
        "educational": "कम जोखिम: यह संदेश धोखाधड़ी की मांग नहीं, बल्कि सुरक्षा या जागरूकता से जुड़ा प्रतीत होता है।",
        "cls_high": "उच्च जोखिम वाले स्कैम संकेत",
        "cls_medium": "संदिग्ध — सावधानी से जांचें",
        "cls_low": "कोई बड़ा स्कैम संकेत नहीं",
        "cat_clean": "कोई स्पष्ट स्कैम पैटर्न नहीं",
        "cat_educational": "जागरूकता / सुरक्षा संदेश",
        "ml_skipped_non_latin": "वर्तमान ML मॉडल केवल अंग्रेज़ी डेटा पर प्रशिक्षित है, इसलिए देवनागरी/गुजराती के लिए केवल नियम-आधारित इंजन का उपयोग किया गया।",
        "ml_skipped_hinglish": "रोमन हिंग्लिश संदेश के लिए अंग्रेज़ी ML मॉडल को छोड़ा गया; हिंग्लिश धोखाधड़ी नियमों ने जाँच की।",
        "ml_unavailable": "ML मॉडल उपलब्ध नहीं था; यह जांच केवल नियम-आधारित पहचान पर आधारित है।",
        "limitations": "यह स्कोर केवल एक संकेतात्मक जोखिम आकलन है, धोखाधड़ी या सुरक्षा की पक्की गारंटी नहीं। हिंदी, गुजराती और हिंग्लिश जांच नियम-आधारित इंजन पर निर्भर करती है।",
    },
    "gu": {
        "high": "ઉચ્ચ જોખમ: આ સંદેશમાં ઓનલાઇન છેતરપિંડીના ઘણા ગંભીર સંકેતો મળ્યા છે.",
        "medium": "મધ્યમ જોખમ: આ સંદેશમાં શંકાસ્પદ સંકેતો છે; આગળ વધતાં પહેલાં સત્તાવાર ખાતરી કરો.",
        "low": "ઓછું જોખમ: તેમાં છેતરપિંડીના કોઈ મોટા સંકેતો મળ્યા નથી, છતાં સાવચેત રહો.",
        "educational": "ઓછું જોખમ: આ સંદેશ છેતરપિંડીની માંગ નહીં પરંતુ સલામતી કે જાગૃતિ સંબંધિત લાગે છે.",
        "cls_high": "ઉચ્ચ જોખમ ધરાવતા સ્કેમ સંકેતો",
        "cls_medium": "શંકાસ્પદ — કાળજીપૂર્વક તપાસો",
        "cls_low": "કોઈ મોટા સ્કેમ સંકેતો નથી",
        "cat_clean": "કોઈ સ્પષ્ટ સ્કેમ પેટર્ન નથી",
        "cat_educational": "જાગૃતિ / સલામતી માર્ગદર્શન",
        "ml_skipped_non_latin": "હાલનું ML મોડેલ માત્ર અંગ્રેજી ડેટા પર આધારિત હોવાથી દેવનાગરી/ગુજરાતી માટે માત્ર નિયમ-આધારિત (Rule-Based) એન્જિન વપરાયું છે.",
        "ml_skipped_hinglish": "રોમન હિંગ્લિશ માટે અંગ્રેજી ML મોડેલ છોડવામાં આવ્યું છે; હિંગ્લિશ છેતરપિંડી નિયમો દ્વારા તપાસ કરવામાં આવી છે.",
        "ml_unavailable": "ML મોડેલ ઉપલબ્ધ ન હોવાથી આ મૂલ્યાંકન માત્ર નિયમ-આધારિત તપાસ પર આધારિત છે.",
        "limitations": "આ સ્કોર માત્ર સૂચક જોખમ મૂલ્યાંકન છે, ખાતરીપૂર્વકની સાબિતી નથી. હિન્દી, ગુજરાતી અને હિંગ્લિશ તપાસ નિયમ-આધારિત એન્જિન પર આધારિત છે.",
    },
}

_RECOMMENDATIONS: dict[str, dict[str, list[str]]] = {
    "en": {
        "high": [
            "Do not share any OTP, UPI PIN, ATM PIN, CVV, or password with anyone — including callers claiming to be bank or police staff.",
            "Do not click links or install screen-sharing apps mentioned in this message.",
            "Preserve the message, screenshots, and sender details as evidence instead of deleting them.",
            "Verify your account status only by opening your official bank app or visiting the official website directly.",
            "If you have already shared details or lost money, call National Cybercrime Helpline 1930 immediately and report at https://cybercrime.gov.in/.",
        ],
        "medium": [
            "Pause before replying, clicking any link, or sending money.",
            "Independently verify the claim through the organization's official app or customer care number.",
            "Never enter a UPI PIN or scan a QR code to receive money or a refund.",
            "Keep a screenshot of this message in case you need to report suspicious activity later.",
        ],
        "low": [
            "No major fraud pattern was triggered, but stay cautious with unexpected links or payment requests.",
            "Never disclose OTPs, PINs, or passwords to anyone.",
            "Verify unsolicited KYC or account alerts only through official bank apps or websites.",
        ],
    },
    "hi": {
        "high": [
            "किसी को भी OTP, UPI पिन, ATM पिन, CVV या पासवर्ड न बताएं — भले ही कॉल करने वाला खुद को बैंक या पुलिस अधिकारी बताए।",
            "इस संदेश में दिए गए किसी भी लिंक पर क्लिक न करें और न ही कोई स्क्रीन-शेयरिंग ऐप इंस्टॉल करें।",
            "संदेश, स्क्रीनशॉट और भेजने वाले का नंबर सबूत के तौर पर संभाल कर रखें, उन्हें डिलीट न करें।",
            "खाते की जांच केवल अपने आधिकारिक बैंक ऐप या आधिकारिक वेबसाइट पर जाकर ही करें।",
            "यदि आपने जानकारी साझा कर दी है या पैसे कट गए हैं, तो तुरंत राष्ट्रीय साइबर हेल्पलाइन 1930 पर कॉल करें और https://cybercrime.gov.in/ पर शिकायत दर्ज करें।",
        ],
        "medium": [
            "जवाब देने, लिंक खोलने या पैसे भेजने से पहले रुकें और जांच करें।",
            "संबंधित संस्था के आधिकारिक ऐप या कस्टमर केयर नंबर से स्वतंत्र रूप से पुष्टि करें।",
            "पैसे या रिफंड पाने के लिए कभी भी UPI पिन न डालें और न ही QR कोड स्कैन करें।",
            "संदिग्ध संदेश का स्क्रीनशॉट सबूत के लिए सुरक्षित रखें।",
        ],
        "low": [
            "इस संदेश में बड़ा खतरा नहीं दिखा, फिर भी अनजान लिंक या पेमेंट अनुरोध से सावधान रहें।",
            "अपना OTP, पिन या पासवर्ड कभी किसी के साथ साझा न करें।",
            "KYC या खाता अपडेट से जुड़े संदेशों की पुष्टि केवल आधिकारिक बैंक ऐप या वेबसाइट से करें।",
        ],
    },
    "gu": {
        "high": [
            "કોઈને પણ OTP, UPI પિન, ATM પિન, CVV કે પાસવર્ડ ન આપો — ભલે ફોન કરનાર વ્યક્તિ પોતાને બેંક કે પોલીસ અધિકારી ગણાવે.",
            "આ સંદેશમાં આપેલી કોઈ પણ લિંક પર ક્લિક ન કરો અને સ્ક્રીન-શેરિંગ એપ ઇન્સ્ટોલ ન કરો.",
            "આ સંદેશ, સ્ક્રીનશૉટ અને મોકલનારની વિગતો પુરાવા તરીકે સાચવી રાખો, ડિલીટ ન કરો.",
            "ખાતાની સ્થિતિ માત્ર તમારી સત્તાવાર બેંક એપ અથવા સત્તાવાર વેબસાઇટ ખોલીને જ તપાસો.",
            "જો તમે માહિતી શેર કરી દીધી હોય કે પૈસા કપાયા હોય, તો તરત જ સાયબર હેલ્પલાઇન 1930 પર કોલ કરો અને https://cybercrime.gov.in/ પર ફરિયાદ નોંધાવો.",
        ],
        "medium": [
            "જવાબ આપતાં, લિંક ખોલતાં કે પૈસા મોકલતાં પહેલાં થોભો અને ચકાસણી કરો.",
            "સંબંધિત સંસ્થાની સત્તાવાર એપ અથવા કસ્ટમર કેર નંબર દ્વારા સ્વતંત્ર રીતે ખાતરી કરો.",
            "પૈસા કે રિફંડ મેળવવા માટે ક્યારેય UPI પિન નાખશો નહીં કે QR કોડ સ્કેન કરશો નહીં.",
            "ભવિષ્યમાં ફરિયાદ કરવાની જરૂર પડે તો આ સંદેશનો સ્ક્રીનશૉટ સાચવી રાખો.",
        ],
        "low": [
            "આ સંદેશમાં કોઈ મોટું જોખમ દેખાયું નથી, છતાં અજાણી લિંક કે પેમેન્ટ વિનંતી સામે સાવધ રહો.",
            "તમારો OTP, પિન કે પાસવર્ડ ક્યારેય કોઈને જણાવશો નહીં.",
            "KYC કે ખાતાની અપડેટની ખાતરી માત્ર સત્તાવાર બેંક એપ કે વેબસાઇટ પરથી જ કરો.",
        ],
    },
}


def build_explanations(
    pre: PreprocessedMessage,
    rule_matches: list[RuleMatch],
    ml_prediction: Optional[MLPrediction],
    assessment: RiskAssessment,
) -> dict[str, object]:
    lang = pre.response_language if pre.response_language in _SUMMARY_COPY else "en"
    copy = _SUMMARY_COPY[lang]
    ind_copy = _INDICATOR_COPY[lang]

    indicators: list[DetectedIndicator] = []
    highlighted: list[HighlightedPhrase] = []
    seen_phrases: set[str] = set()

    for match in rule_matches:
        indicators.append(
            DetectedIndicator(
                title=ind_copy[match.title_key],
                description=ind_copy[match.description_key],
                severity=match.severity,
                phrase=match.phrase,
            )
        )
        lowered_phrase = match.phrase.lower()
        if lowered_phrase not in seen_phrases and match.phrase in pre.original_text:
            seen_phrases.add(lowered_phrase)
            highlighted.append(
                HighlightedPhrase(
                    phrase=match.phrase,
                    severity=match.severity,
                    reason=ind_copy[match.phrase_reason_key],
                )
            )

    band = assessment.risk_level
    if pre.is_educational_context and band == "low" and not indicators:
        summary = copy["educational"]
        category = copy["cat_educational"]
    else:
        summary = copy[band]
        category = assessment.primary_category or copy["cat_clean"]

    classification = copy[f"cls_{band}"]

    if ml_prediction is None or not ml_prediction.available:
        ai_explanation = copy["ml_unavailable"]
    elif not ml_prediction.applicable:
        if ml_prediction.status == "skipped_hinglish_unvalidated":
            ai_explanation = copy["ml_skipped_hinglish"]
        else:
            ai_explanation = copy["ml_skipped_non_latin"]
    else:
        prob_pct = round((ml_prediction.spam_probability or 0.0) * 100)
        if lang == "hi":
            ai_explanation = (
                f"अंग्रेज़ी TF-IDF + लॉजिस्टिक रिग्रेशन मॉडल आउटपुट: {prob_pct}% "
                "(ऐतिहासिक अंग्रेज़ी SMS डेटा पर आधारित सांकेतिक पठन, गारंटी नहीं)।"
            )
        elif lang == "gu":
            ai_explanation = (
                f"અંગ્રેજી TF-IDF + લોજિસ્ટિક રિગ્રેશન મોડેલ આઉટપુટ: {prob_pct}% "
                "(અંગ્રેજી SMS ડેટા પર આધારિત સૂચક માપ, ખાતરી નથી)."
            )
        else:
            ai_explanation = (
                f"English TF-IDF + Logistic Regression classifier output: {prob_pct}% "
                "(indicative score from English SMS spam training data, not a fraud probability)."
            )

    if indicators:
        titles = "; ".join(ind.title for ind in indicators[:4])
        if lang == "hi":
            rule_explanation = f"{len(indicators)} नियम-आधारित संकेत मिले: {titles}।"
        elif lang == "gu":
            rule_explanation = f"{len(indicators)} નિયમ-આધારિત સંકેતો મળ્યા: {titles}."
        else:
            rule_explanation = f"Detected {len(indicators)} rule-based indicator(s): {titles}."
    else:
        if lang == "hi":
            rule_explanation = "नियम-आधारित इंजन को कोई स्पष्ट धोखाधड़ी संकेत नहीं मिला।"
        elif lang == "gu":
            rule_explanation = "નિયમ-આધારિત એન્જિનને કોઈ સ્પષ્ટ છેતરપિંડીનો સંકેત મળ્યો નથી."
        else:
            rule_explanation = "The rule-based engine did not find specific fraud-demand patterns."

    return {
        "classification": classification,
        "category": category,
        "summary": summary,
        "detected_indicators": indicators,
        "highlighted_phrases": highlighted,
        "explanation": ScanExplanation(
            ai_explanation=ai_explanation,
            rule_explanation=rule_explanation,
            summary=summary,
        ),
        "safety_recommendations": list(_RECOMMENDATIONS[lang][band]),
        "limitations": copy["limitations"],
    }