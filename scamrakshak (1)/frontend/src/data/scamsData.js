const SCAMS_BY_LANG = {
  en: [
    {
      slug: 'upi-payment-scams',
      title: 'UPI payment scams',
      shortDesc: '“Collect request” tricks that take money instead of sending it.',
      howItWorks:
        'You are told money is on its way to you, such as a refund or payment for an item you are selling. Instead, the scammer sends a UPI Collect Request or QR code. Entering your UPI PIN always sends money out of your account—it is never needed to receive money.',
      exampleSegments: [
        { text: 'Rahul S. has sent ₹4,999. ', flagged: false },
        {
          text: 'Enter your UPI PIN',
          flagged: true,
          reason: 'A PIN is only ever required to send money, never to receive it.',
        },
        { text: ' to receive the amount in your account.', flagged: false },
      ],
      signs: [
        'A payment “request” appears when you expect to receive money',
        'A buyer or stranger asks you to scan a QR code or approve a request to “receive” a refund',
        'Urgent pressure to approve immediately before the link expires',
      ],
      prevention: [
        'Remember: you never need to enter a UPI PIN or scan a QR code to receive money',
        'Read every payment screen carefully—if it says “Pay” or asks for a PIN, money will leave your account',
        'Verify buyer/seller identity independently before trading online',
      ],
      ifTargeted: [
        'Decline the request immediately and do not enter your UPI PIN',
        'Preserve screenshots of the chat, request screen, and sender UPI ID as evidence',
        'If money left your account, contact your bank/payment app immediately and call 1930',
      ],
    },
    {
      slug: 'banking-and-kyc',
      title: 'Banking and KYC scams',
      shortDesc: 'Fake account-suspension threats with an unsolicited link to “update”.',
      howItWorks:
        'A message warns that your bank account, card, or wallet will be blocked today unless you update your KYC through a link. The link opens a look-alike website designed to steal your login credentials, card numbers, PAN, or OTP.',
      exampleSegments: [
        { text: 'Dear customer, your SBI account ', flagged: false },
        {
          text: 'will be blocked today',
          flagged: true,
          reason: 'Urgent same-day threat designed to make you panic.',
        },
        { text: '. ', flagged: false },
        {
          text: 'Update KYC immediately',
          flagged: true,
          reason: 'Do not trust unsolicited KYC links sent in messages.',
        },
        { text: ' at ', flagged: false },
        {
          text: 'sbi-kyc-update.in/verify',
          flagged: true,
          reason: 'Look-alike address, not the bank’s official website.',
        },
        { text: '.', flagged: false },
      ],
      signs: [
        'A same-day deadline threatening account closure or penalty',
        'An unsolicited web link that does not match your bank’s official domain',
        'A form asking for debit card numbers, CVV, PIN, or OTPs',
      ],
      prevention: [
        'Do not trust unsolicited KYC links. Verify through your bank’s official app, website, or verified customer-care channel',
        'Type your bank’s official web address yourself instead of tapping links in messages',
        'Check KYC status directly inside your bank’s official mobile app or at a branch',
      ],
      ifTargeted: [
        'Do not click or reply. Preserve the suspicious message and relevant screenshots as evidence',
        'If you entered card or login details, call your bank using the number printed on your card immediately',
        'Report suspected financial fraud on 1930 and cybercrime.gov.in',
      ],
    },
    {
      slug: 'otp-theft',
      title: 'OTP theft',
      shortDesc: 'Any request for your OTP is a request for access to your money or account.',
      howItWorks:
        'A caller or message pretends to be customer support, a delivery agent, a bank representative, or an acquaintance and asks for the one-time password (OTP) sent to your phone. Sharing that code allows them to authorize a transaction or take over your account.',
      exampleSegments: [
        { text: 'This is bank support. We are reversing a wrong charge. ', flagged: false },
        {
          text: 'Share the 6-digit OTP',
          flagged: true,
          reason: 'Sharing an OTP hands over authorization for payments or logins.',
        },
        { text: ' sent to your phone ', flagged: false },
        {
          text: 'within 2 minutes',
          flagged: true,
          reason: 'Artificial urgency prevents you from verifying.',
        },
        { text: '.', flagged: false },
      ],
      signs: [
        'Someone asks you to read an OTP aloud, forward an SMS, or type a code into a form',
        'They claim it is needed to “cancel” a transaction, claim a prize, or verify a parcel',
        'Pressure not to hang up or check with anyone else',
      ],
      prevention: [
        'Never disclose your OTP to anyone, including someone claiming to be bank staff',
        'Read the full OTP SMS—banks state clearly what the OTP will authorize (such as a debit amount)',
        'Hang up and call your bank’s official number printed on the back of your debit/credit card',
      ],
      ifTargeted: [
        'End the call or stop replying immediately and preserve call logs and messages as evidence',
        'If you already shared an OTP, contact your bank at once to freeze your account/card',
        'Call 1930 immediately and submit a complaint at cybercrime.gov.in',
      ],
    },
    {
      slug: 'fake-jobs',
      title: 'Fake job offers',
      shortDesc: 'Easy daily pay, followed by registration fees or paid “task” deposits.',
      howItWorks:
        'Messages promise high daily income for simple tasks like liking videos or rating products from home. Once you move to WhatsApp or Telegram, they may pay a small initial amount to build trust, then demand deposits or registration fees that you cannot withdraw.',
      exampleSegments: [
        { text: 'Hiring now! ', flagged: false },
        {
          text: 'Earn ₹3,000 to ₹5,000 daily',
          flagged: true,
          reason: 'Unusually high pay for effortless part-time tasks.',
        },
        { text: ' rating products from home. ', flagged: false },
        {
          text: 'Message our manager on WhatsApp',
          flagged: true,
          reason: 'Moves quickly to private chat outside official hiring portals.',
        },
        { text: ' to start today.', flagged: false },
      ],
      signs: [
        'Pay that is far higher than normal for simple online tasks',
        'Recruiters asking for a registration fee, training deposit, or security money',
        'Moving communication quickly onto personal WhatsApp or Telegram groups',
      ],
      prevention: [
        'Genuine employers do not ask job applicants to pay money to get hired or unlock earnings',
        'Look up the company independently and verify openings on its official careers page',
        'Never transfer money into “prepaid task” wallets to earn commissions',
      ],
      ifTargeted: [
        'Stop sending any more money, even if they promise it will unlock earlier deposits',
        'Preserve chat history, Telegram handles, payment receipts, and UPI IDs as evidence',
        'Call 1930 and report at cybercrime.gov.in',
      ],
    },
    {
      slug: 'investment-schemes',
      title: 'Investment scams',
      shortDesc: 'Guaranteed high returns that no legitimate investment can promise.',
      howItWorks:
        'Scammers add users to VIP trading groups or pitch fake stock/crypto apps showing fabricated profits. Small early withdrawals may be allowed to gain trust, followed by large deposits that get blocked behind fake “tax” or “unlock” fees.',
      exampleSegments: [
        { text: 'Join our VIP trading group. ', flagged: false },
        {
          text: 'Guaranteed 30% returns every week',
          flagged: true,
          reason: 'No legitimate market investment can guarantee fixed high returns.',
        },
        { text: '. ', flagged: false },
        {
          text: 'Limited seats, invest today',
          flagged: true,
          reason: 'False scarcity pressures you into skipping verification.',
        },
        { text: '.', flagged: false },
      ],
      signs: [
        'Promises of guaranteed, risk-free, or unusually high weekly/monthly profits',
        'Unknown APK/trading apps downloaded outside official app stores',
        'Demands for extra “tax” or “processing fees” before you can withdraw your own money',
      ],
      prevention: [
        'No genuine market investment can guarantee returns',
        'Verify investment advisers and brokers directly on SEBI’s official website',
        'Never install trading apps sent via WhatsApp or Telegram links',
      ],
      ifTargeted: [
        'Do not transfer additional fees or “taxes” to recover locked funds',
        'Preserve app screenshots, group details, bank transfer UTRs, and messages as evidence',
        'Call 1930 immediately and file a report at cybercrime.gov.in',
      ],
    },
    {
      slug: 'digital-arrest',
      title: 'Digital arrest scams',
      shortDesc: 'Callers posing as police or officials. No agency arrests anyone by video.',
      howItWorks:
        'Fraudsters impersonate police, CBI, customs, or cyber-cell officers on a phone or video call, claiming a parcel or Aadhaar number in your name is linked to a crime. They keep victims isolated on video under “digital arrest” and demand money to verify or settle the case.',
      exampleSegments: [
        { text: 'This is the Cyber Cell. A parcel in your name has illegal items. You are under ', flagged: false },
        {
          text: 'digital arrest',
          flagged: true,
          reason: 'Indian law enforcement does not conduct arrests over video calls.',
        },
        { text: '. ', flagged: false },
        {
          text: 'Do not disconnect or tell anyone',
          flagged: true,
          reason: 'Isolation prevents you from checking with family or real police.',
        },
        { text: '.', flagged: false },
      ],
      signs: [
        'An “arrest”, court hearing, or interrogation conducted over WhatsApp or Skype video',
        'Strict orders not to disconnect the call or speak with family members',
        'Demands to transfer money to a “verification” or “RBI” account to clear your name',
      ],
      prevention: [
        'No government or law-enforcement agency arrests or interrogates citizens via video call',
        'Official agencies never ask you to transfer money to prove your innocence',
        'Hang up calmly and verify with a trusted family member or your local police station',
      ],
      ifTargeted: [
        'Disconnect the call right away and do not transfer any money',
        'Preserve the caller’s phone numbers, video call screenshots, and any bank details sent',
        'Report immediately via 1930 and cybercrime.gov.in',
      ],
    },
    {
      slug: 'phishing-websites',
      title: 'Phishing websites and links',
      shortDesc: 'Look-alike web pages built to capture your login, card, or personal details.',
      howItWorks:
        'A message includes a shortened link or a web address that mimics a real bank, courier, electricity board, or government service. Opening the page and submitting details hands them straight to attackers.',
      exampleSegments: [
        { text: 'Your parcel is on hold. Pay ₹25 customs fee at ', flagged: false },
        {
          text: 'indiapost-redelivery.top/pay',
          flagged: true,
          reason: 'Suspicious domain ending mimicking an official postal service.',
        },
        { text: '.', flagged: false },
      ],
      signs: [
        'Misspelled brand names, extra hyphens, or unusual endings like .top, .xyz, or .icu',
        'Shortened links (bit.ly, tinyurl) hiding the real destination in official-sounding texts',
        'Unexpected messages asking for a small fee to avoid a big penalty or missed parcel',
      ],
      prevention: [
        'Inspect links in ScamRakshak before opening them—never open an unverified link',
        'Visit banks, couriers, and government portals by typing their official address yourself',
        'Remember that “No Known Threat Detected” only means it was not on checked lists—still stay cautious',
      ],
      ifTargeted: [
        'Close the page immediately without submitting any details, and preserve screenshots of the message',
        'If you entered card details or passwords, contact your bank right away and change your password',
        'Call 1930 if any financial loss occurred or details were exposed',
      ],
    },
  ],

  hi: [
    {
      slug: 'upi-payment-scams',
      title: 'UPI भुगतान ठगी',
      shortDesc: 'पैसे भेजने का झांसा देकर खाते से पैसे काटने वाला “Collect Request” जाल।',
      howItWorks:
        'ठग कहते हैं कि वे आपको रिफ़ंड या किसी सामान का भुगतान भेज रहे हैं, लेकिन असल में UPI Collect Request या QR कोड भेजते हैं। UPI PIN केवल पैसे भेजने के लिए डाला जाता है, पैसे पाने के लिए कभी नहीं।',
      exampleSegments: [
        { text: 'राहुल एस. ने ₹4,999 भेजे हैं। पैसे पाने के लिए ', flagged: false },
        { text: 'अपना UPI PIN डालें', flagged: true, reason: 'पैसे पाने के लिए कभी भी UPI PIN की ज़रूरत नहीं होती।' },
        { text: '।', flagged: false },
      ],
      signs: [
        'पैसे मिलने की उम्मीद के समय “Pay” या भुगतान अनुरोध दिखाई देना',
        'रिफ़ंड “प्राप्त करने” के लिए QR कोड स्कैन करने को कहना',
        'लिंक समाप्त होने का डर दिखाकर तुरंत मंजूरी देने का दबाव',
      ],
      prevention: [
        'याद रखें: पैसे पाने के लिए कभी UPI PIN डालने या QR स्कैन करने की ज़रूरत नहीं होती',
        'हर स्क्रीन ध्यान से पढ़ें—यदि “Pay” लिखा है तो आपके खाते से पैसे कटेंगे',
        'ऑनलाइन खरीद-बिक्री से पहले सामने वाले की पहचान स्वतंत्र रूप से जाँचें',
      ],
      ifTargeted: [
        'अनुरोध को तुरंत अस्वीकार करें और अपना UPI PIN न डालें',
        'चैट, भुगतान अनुरोध स्क्रीन और सामने वाले की UPI आईडी के स्क्रीनशॉट सबूत के तौर पर रखें',
        'पैसे कट गए हों तो तुरंत बैंक/पेमेंट ऐप से संपर्क करें और 1930 पर कॉल करें',
      ],
    },
    {
      slug: 'banking-and-kyc',
      title: 'बैंकिंग और नकली KYC ठगी',
      shortDesc: 'खाता बंद होने की धमकी के साथ अनचाहा “KYC अपडेट” लिंक।',
      howItWorks:
        'संदेश में चेतावनी दी जाती है कि आज KYC अपडेट न करने पर आपका बैंक खाता बंद हो जाएगा। लिंक बैंक जैसी नकली वेबसाइट खोलता है जहाँ लॉगिन, कार्ड नंबर, PAN या OTP चुराए जाते हैं।',
      exampleSegments: [
        { text: 'प्रिय ग्राहक, आपका SBI खाता ', flagged: false },
        { text: 'आज बंद हो जाएगा', flagged: true, reason: 'घबराहट पैदा करने वाली तत्काल धमकी।' },
        { text: '। ', flagged: false },
        { text: 'तुरंत KYC अपडेट करें', flagged: true, reason: 'संदेशों में आए अनचाहे KYC लिंक पर भरोसा न करें।' },
        { text: ' ', flagged: false },
        { text: 'sbi-kyc-update.in/verify', flagged: true, reason: 'नकली जैसा दिखने वाला वेब पता।' },
        { text: ' पर।', flagged: false },
      ],
      signs: [
        'उसी दिन खाता बंद होने या जुर्माने की धमकी',
        'ऐसा अनचाहा वेब लिंक जो बैंक के आधिकारिक डोमेन से मेल नहीं खाता',
        'डेबिट कार्ड नंबर, CVV, PIN या OTP माँगने वाला फ़ॉर्म',
      ],
      prevention: [
        'अनचाहे KYC लिंक पर भरोसा न करें। अपने बैंक के आधिकारिक ऐप, वेबसाइट या सत्यापित कस्टमर-केयर से पुष्टि करें',
        'संदेश के लिंक पर क्लिक करने के बजाय बैंक का आधिकारिक पता स्वयं टाइप करें',
        'अपने बैंक के आधिकारिक ऐप या शाखा में जाकर KYC स्थिति जाँचें',
      ],
      ifTargeted: [
        'लिंक पर क्लिक न करें और जवाब न दें। संदेश और स्क्रीनशॉट सबूत के रूप में सुरक्षित रखें',
        'यदि कार्ड या लॉगिन जानकारी भर दी है, तो तुरंत अपने कार्ड पर छपे बैंक नंबर पर कॉल करें',
        '1930 और cybercrime.gov.in पर तुरंत शिकायत दर्ज करें',
      ],
    },
    {
      slug: 'otp-theft',
      title: 'OTP चोरी',
      shortDesc: 'OTP माँगने का मतलब आपके पैसे या खाते तक पहुँच माँगना है।',
      howItWorks:
        'कॉलर या संदेश भेजने वाला बैंक, डिलीवरी या कस्टमर सपोर्ट बनने का नाटक कर फ़ोन पर आया OTP पूछता है। OTP बताते ही वे भुगतान मंजूर कर सकते हैं या खाते पर कब्ज़ा कर सकते हैं।',
      exampleSegments: [
        { text: 'हम बैंक सपोर्ट से बोल रहे हैं। गलत चार्ज रद्द करने के लिए ', flagged: false },
        { text: '6 अंकों का OTP बताएं', flagged: true, reason: 'OTP बताने से भुगतान या लॉगिन की अनुमति मिल जाती है।' },
        { text: ' जो अभी भेजा गया है।', flagged: false },
      ],
      signs: [
        'कोई व्यक्ति फ़ोन पर OTP पढ़कर बताने या संदेश में भेजने को कहे',
        'लेन-देन रद्द करने, इनाम पाने या पार्सल सत्यापन का बहाना बनाए',
        'कॉल न काटने या किसी से बात न करने का दबाव डाले',
      ],
      prevention: [
        'किसी को भी अपना OTP न बताएं, चाहे वह बैंक कर्मचारी होने का दावा ही क्यों न करे',
        'पूरा OTP SMS पढ़ें—बैंक साफ़ लिखता है कि OTP किस काम या राशि के लिए है',
        'कॉल काटें और अपने कार्ड के पीछे छपे आधिकारिक बैंक नंबर पर स्वयं कॉल करें',
      ],
      ifTargeted: [
        'कॉल तुरंत काटें और कॉल लॉग व संदेश सबूत के रूप में सुरक्षित रखें',
        'यदि OTP बता दिया है, तो तुरंत बैंक से संपर्क कर खाता या कार्ड फ़्रीज़ कराएं',
        'तुरंत 1930 पर कॉल करें और cybercrime.gov.in पर शिकायत करें',
      ],
    },
    {
      slug: 'fake-jobs',
      title: 'नकली नौकरी ऑफ़र',
      shortDesc: 'घर बैठे भारी दैनिक कमाई का लालच, फिर पंजीकरण या टास्क के नाम पर पैसे माँगना।',
      howItWorks:
        'वीडियो लाइक करने या प्रोडक्ट रेट करने जैसे आसान काम के लिए हज़ारों रुपये रोज़ का वादा किया जाता है। WhatsApp या Telegram पर ले जाकर पहले छोटी रकम दी जाती है और फिर बड़े डिपॉज़िट फँसा लिए जाते हैं।',
      exampleSegments: [
        { text: 'भर्ती शुरू! घर बैठे ', flagged: false },
        { text: 'रोज़ ₹3,000 से ₹5,000 कमाएं', flagged: true, reason: 'साधारण काम के लिए असामान्य रूप से ज़्यादा कमाई का झांसा।' },
        { text: '। शुरू करने के लिए ', flagged: false },
        { text: 'WhatsApp पर मैनेजर को मैसेज करें', flagged: true, reason: 'आधिकारिक पोर्टल से हटाकर निजी चैट पर बुलाना।' },
        { text: '।', flagged: false },
      ],
      signs: [
        'आसान ऑनलाइन काम के लिए अत्यधिक वेतन का दावा',
        'पंजीकरण शुल्क, प्रशिक्षण या सिक्योरिटी जमा करने की माँग',
        'बातचीत को निजी WhatsApp या Telegram ग्रुप में ले जाना',
      ],
      prevention: [
        'असली नियोक्ता नौकरी देने या कमाई निकालने के लिए कभी पैसे नहीं माँगते',
        'कंपनी की आधिकारिक वेबसाइट पर जाकर स्वयं भर्ती की पुष्टि करें',
        'कमीशन कमाने के लिए “प्रीपेड टास्क” वॉलेट में पैसे न डालें',
      ],
      ifTargeted: [
        'आगे कोई पैसा न भेजें, चाहे वे पिछला पैसा निकालने का वादा ही क्यों न करें',
        'चैट, Telegram आईडी, रसीद और UPI आईडी सबूत के तौर पर सुरक्षित रखें',
        '1930 पर कॉल करें और cybercrime.gov.in पर रिपोर्ट करें',
      ],
    },
    {
      slug: 'investment-schemes',
      title: 'निवेश ठगी',
      shortDesc: 'निश्चित भारी मुनाफ़े का वादा जो कोई वैध निवेश नहीं कर सकता।',
      howItWorks:
        'ठग लोगों को VIP ट्रेडिंग ग्रुप में जोड़कर नकली मुनाफ़ा दिखाते हैं। भरोसा जीतने के लिए शुरुआत में छोटी निकासी की अनुमति देकर बाद में बड़ी रकम नकली “टैक्स” या “अनलॉक शुल्क” के नाम पर अटका दी जाती है।',
      exampleSegments: [
        { text: 'हमारे VIP ट्रेडिंग ग्रुप से जुड़ें। ', flagged: false },
        { text: 'हर सप्ताह 30% पक्का मुनाफ़ा', flagged: true, reason: 'कोई भी वैध बाज़ार निवेश निश्चित मुनाफ़े की गारंटी नहीं दे सकता।' },
        { text: '। ', flagged: false },
        { text: 'सीमित सीटें, आज ही निवेश करें', flagged: true, reason: 'जल्दबाज़ी में बिना जाँचे निर्णय लेने का दबाव।' },
        { text: '।', flagged: false },
      ],
      signs: [
        'गारंटीड, जोखिम-मुक्त या असाधारण साप्ताहिक/मासिक रिटर्न का वादा',
        'आधिकारिक ऐप स्टोर से बाहर से APK या अज्ञात ट्रेडिंग ऐप डाउनलोड कराना',
        'अपना पैसा निकालने से पहले “टैक्स” या “प्रोसेसिंग फ़ीस” माँगना',
      ],
      prevention: [
        'कोई भी असली बाज़ार निवेश रिटर्न की गारंटी नहीं दे सकता',
        'निवेश सलाहकार या ब्रोकर का पंजीकरण SEBI की आधिकारिक वेबसाइट पर जाँचें',
        'WhatsApp या Telegram लिंक से भेजे गए ट्रेडिंग ऐप इंस्टॉल न करें',
      ],
      ifTargeted: [
        'अटके पैसे वापस पाने के लिए अतिरिक्त “टैक्स” या शुल्क न भेजें',
        'ऐप स्क्रीनशॉट, ग्रुप विवरण, बैंक UTR और संदेश सबूत के रूप में रखें',
        'तुरंत 1930 पर कॉल करें और cybercrime.gov.in पर रिपोर्ट दर्ज करें',
      ],
    },
    {
      slug: 'digital-arrest',
      title: 'डिजिटल अरेस्ट ठगी',
      shortDesc: 'अधिकारी बनकर वीडियो कॉल से डराना। कोई एजेंसी वीडियो पर गिरफ्तार नहीं करती।',
      howItWorks:
        'ठग पुलिस, CBI, कस्टम या साइबर सेल अधिकारी बनकर पार्सल या आधार को अपराध से जुड़ा बताते हैं। वे पीड़ित को वीडियो कॉल पर “डिजिटल अरेस्ट” में रखकर अकेला रखते हैं और केस निपटाने के लिए पैसे मँगवाते हैं।',
      exampleSegments: [
        { text: 'हम साइबर सेल से हैं। आपके पार्सल में अवैध सामान है। आप ', flagged: false },
        { text: 'डिजिटल अरेस्ट', flagged: true, reason: 'भारतीय कानून प्रवर्तन वीडियो कॉल पर गिरफ्तारी नहीं करता।' },
        { text: ' में हैं। ', flagged: false },
        { text: 'कॉल न काटें और किसी को न बताएं', flagged: true, reason: 'परिवार या असली पुलिस से जाँचने से रोकने के लिए।' },
        { text: '।', flagged: false },
      ],
      signs: [
        'WhatsApp या Skype वीडियो कॉल पर “गिरफ्तारी” या पूछताछ',
        'कॉल न काटने और परिवार से बात न करने का सख्त आदेश',
        'बेगुनाही साबित करने के लिए “सत्यापन” या “RBI” खाते में पैसे ट्रांसफर करने की माँग',
      ],
      prevention: [
        'कोई भी सरकारी या पुलिस एजेंसी वीडियो कॉल पर गिरफ्तारी या पूछताछ नहीं करती',
        'आधिकारिक एजेंसियाँ कभी निर्दोष साबित करने के लिए पैसे ट्रांसफर करने को नहीं कहतीं',
        'शांत रहें, कॉल काटें और परिवार या नजदीकी पुलिस थाने से पुष्टि करें',
      ],
      ifTargeted: [
        'कॉल तुरंत बंद करें और कोई पैसा ट्रांसफर न करें',
        'कॉलर के नंबर, वीडियो कॉल स्क्रीनशॉट और भेजी गई बैंक जानकारी सुरक्षित रखें',
        'तुरंत 1930 और cybercrime.gov.in पर रिपोर्ट करें',
      ],
    },
    {
      slug: 'phishing-websites',
      title: 'फ़िशिंग वेबसाइटें और संदिग्ध लिंक',
      shortDesc: 'लॉगिन, कार्ड या निजी जानकारी चुराने के लिए बनाए गए नकली वेब पेज।',
      howItWorks:
        'संदेश में छोटा किया गया लिंक या किसी बैंक, कूरियर, बिजली बोर्ड या सरकारी पोर्टल जैसा दिखने वाला पता होता है। पेज खोलकर जानकारी भरते ही वह सीधे हमलावरों के पास पहुँच जाती है।',
      exampleSegments: [
        { text: 'आपका पार्सल रुका हुआ है। ₹25 कस्टम शुल्क भरें: ', flagged: false },
        { text: 'indiapost-redelivery.top/pay', flagged: true, reason: 'आधिकारिक डाक सेवा जैसा दिखने वाला संदिग्ध डोमेन।' },
        { text: '।', flagged: false },
      ],
      signs: [
        'ब्रांड नाम की गलत स्पेलिंग, अतिरिक्त हाइफ़न या .top, .xyz जैसे अजीब एक्सटेंशन',
        'आधिकारिक लगने वाले संदेशों में bit.ly या tinyurl जैसे शॉर्ट लिंक',
        'जुर्माने या पार्सल रद्द होने से बचने के लिए छोटा शुल्क भरने का अनचाहा संदेश',
      ],
      prevention: [
        'लिंक खोलने से पहले ScamRakshak में जाँचें—असत्यापित लिंक कभी न खोलें',
        'बैंक, कूरियर या सरकारी वेबसाइट का आधिकारिक पता स्वयं टाइप करके खोलें',
        '“कोई ज्ञात खतरा नहीं मिला” का अर्थ पूर्ण सुरक्षा नहीं है—सतर्क रहें',
      ],
      ifTargeted: [
        'बिना कोई विवरण भरे पेज तुरंत बंद करें और संदेश के स्क्रीनशॉट सुरक्षित रखें',
        'यदि कार्ड या पासवर्ड डाल दिया है, तो तुरंत बैंक को कॉल करें और पासवर्ड बदलें',
        'वित्तीय नुकसान या जानकारी साझा होने पर तुरंत 1930 पर कॉल करें',
      ],
    },
  ],

  gu: [
    {
      slug: 'upi-payment-scams',
      title: 'UPI ચુકવણી છેતરપિંડી',
      shortDesc: 'પૈસા મોકલવાના બહાને ખાતામાંથી પૈસા ઉપાડી લેતી “Collect Request” ચાલ.',
      howItWorks:
        'છેતરપિંડી કરનાર કહે છે કે તેઓ તમને રિફંડ કે વસ્તુના પૈસા મોકલી રહ્યા છે, પરંતુ હકીકતમાં UPI Collect Request કે QR કોડ મોકલે છે. UPI PIN ફક્ત પૈસા મોકલવા માટે જ વપરાય છે, પૈસા મેળવવા માટે ક્યારેય નહીં.',
      exampleSegments: [
        { text: 'રાહુલ એસ. એ ₹4,999 મોકલ્યા છે. પૈસા મેળવવા માટે ', flagged: false },
        { text: 'તમારો UPI PIN દાખલ કરો', flagged: true, reason: 'પૈસા મેળવવા માટે ક્યારેય UPI PIN ની જરૂર હોતી નથી.' },
        { text: '.', flagged: false },
      ],
      signs: [
        'પૈસા આવવાની અપેક્ષા હોય ત્યારે “Pay” કે ચુકવણીની વિનંતી દેખાય',
        'રિફંડ “મેળવવા” માટે QR કોડ સ્કેન કરવા કહેવામાં આવે',
        'લિંક બંધ થઈ જશે તેવું કહીને તરત મંજૂરી આપવાનું દબાણ',
      ],
      prevention: [
        'યાદ રાખો: પૈસા મેળવવા માટે ક્યારેય UPI PIN નાખવો કે QR કોડ સ્કેન કરવો પડતો નથી',
        'દરેક સ્ક્રીન ધ્યાનથી વાંચો—જો “Pay” લખ્યું હોય તો પૈસા તમારા ખાતામાંથી જશે',
        'ઓનલાઇન ખરીદ-વેચાણ પહેલાં સામેની વ્યક્તિની ઓળખ અલગથી ચકાસો',
      ],
      ifTargeted: [
        'વિનંતી તરત નકારો અને તમારો UPI PIN દાખલ કરશો નહીં',
        'ચેટ, વિનંતી સ્ક્રીન અને મોકલનારની UPI ID ના સ્ક્રીનશૉટ પુરાવા તરીકે સાચવો',
        'જો ખાતામાંથી પૈસા ગયા હોય તો તરત બેંક/પેમેન્ટ એપનો સંપર્ક કરો અને 1930 પર કૉલ કરો',
      ],
    },
    {
      slug: 'banking-and-kyc',
      title: 'બેંકિંગ અને નકલી KYC છેતરપિંડી',
      shortDesc: 'ખાતું બંધ કરવાની ધમકી સાથે અનિચ્છિત “KYC અપડેટ” લિંક.',
      howItWorks:
        'મેસેજમાં ધમકી આપવામાં આવે છે કે આજે KYC અપડેટ ન કરો તો બેંક ખાતું બંધ થઈ જશે. લિંક બેંક જેવી નકલી સાઇટ ખોલે છે જે લોગિન, કાર્ડ નંબર, PAN કે OTP ચોરી લે છે.',
      exampleSegments: [
        { text: 'પ્રિય ગ્રાહક, તમારું SBI ખાતું ', flagged: false },
        { text: 'આજે બંધ થઈ જશે', flagged: true, reason: 'ગભરાટ ફેલાવતી તાત્કાલિક ધમકી.' },
        { text: '. ', flagged: false },
        { text: 'તરત KYC અપડેટ કરો', flagged: true, reason: 'મેસેજમાં આવેલી અનિચ્છિત KYC લિંક પર વિશ્વાસ ન કરો.' },
        { text: ' ', flagged: false },
        { text: 'sbi-kyc-update.in/verify', flagged: true, reason: 'બેંકની સત્તાવાર સાઇટ જેવું દેખાતું નકલી સરનામું.' },
        { text: ' પર.', flagged: false },
      ],
      signs: [
        'એક જ દિવસમાં ખાતું બંધ કરવાની કે દંડની ધમકી',
        'બેંકના સત્તાવાર ડોમેન સાથે મેળ ન ખાતી અનિચ્છિત વેબ લિંક',
        'ડેબિટ કાર્ડ નંબર, CVV, PIN કે OTP માંગતું ફોર્મ',
      ],
      prevention: [
        'અનિચ્છિત KYC લિંક પર વિશ્વાસ ન કરો. તમારી બેંકની સત્તાવાર એપ, વેબસાઇટ અથવા ચકાસાયેલ કસ્ટમર-કેર દ્વારા ખાતરી કરો',
        'મેસેજની લિંક દબાવવાને બદલે બેંકનું સત્તાવાર સરનામું જાતે ટાઇપ કરો',
        'બેંકની સત્તાવાર મોબાઇલ એપ કે શાખામાં જઈને KYC સ્થિતિ તપાસો',
      ],
      ifTargeted: [
        'ક્લિક કરશો નહીં કે જવાબ આપશો નહીં. મેસેજ અને સ્ક્રીનશૉટ પુરાવા તરીકે સાચવો',
        'જો કાર્ડ કે લોગિન વિગતો દાખલ કરી હોય, તો તરત તમારા કાર્ડ પર છપાયેલા નંબર પર બેંકને કૉલ કરો',
        '1930 અને cybercrime.gov.in પર તરત ફરિયાદ નોંધાવો',
      ],
    },
    {
      slug: 'otp-theft',
      title: 'OTP ચોરી',
      shortDesc: 'OTP માંગવો એટલે તમારા પૈસા કે ખાતાની ચાવી માંગવી.',
      howItWorks:
        'કૉલર કે મેસેજ મોકલનાર બેંક, ડિલિવરી કે સપોર્ટ સ્ટાફ બનીને ફોન પર આવેલો OTP પૂછે છે. OTP આપતા જ તેઓ ચુકવણી મંજૂર કરી શકે છે કે ખાતા પર કબજો કરી શકે છે.',
      exampleSegments: [
        { text: 'આ બેંક સપોર્ટ છે. ખોટો ચાર્જ રદ કરવા ', flagged: false },
        { text: '6 અંકનો OTP જણાવો', flagged: true, reason: 'OTP આપવાથી ચુકવણી કે લોગિનની મંજૂરી મળી જાય છે.' },
        { text: ' જે હમણાં આવ્યો છે.', flagged: false },
      ],
      signs: [
        'કોઈ વ્યક્તિ ફોન પર OTP વાંચીને કહેવા કે મેસેજમાં મોકલવા કહે',
        'વ્યવહાર રદ કરવા, ઇનામ મેળવવા કે પાર્સલ ચકાસવાનું બહાનું આપે',
        'ફોન ન કાપવા કે કોઈને ન પૂછવા દબાણ કરે',
      ],
      prevention: [
        'કોઈને પણ તમારો OTP જણાવશો નહીં, ભલે તે બેંક કર્મચારી હોવાનો દાવો કરે',
        'સંપૂર્ણ OTP SMS વાંચો—બેંક સ્પષ્ટ લખે છે કે OTP કઈ રકમ કે કામ માટે છે',
        'કૉલ કાપીને તમારા કાર્ડ પાછળ છપાયેલા સત્તાવાર નંબર પર જાતે કૉલ કરો',
      ],
      ifTargeted: [
        'કૉલ તરત કાપો અને કૉલ લૉગ તથા મેસેજ પુરાવા તરીકે સાચવો',
        'જો OTP આપી દીધો હોય, તો તરત બેંકનો સંપર્ક કરીને ખાતું/કાર્ડ બંધ કરાવો',
        'તરત 1930 પર કૉલ કરો અને cybercrime.gov.in પર ફરિયાદ કરો',
      ],
    },
    {
      slug: 'fake-jobs',
      title: 'નકલી નોકરીની ઑફર',
      shortDesc: 'ઘરે બેઠાં ઊંચી દૈનિક કમાણીની લાલચ, પછી ફી કે ટાસ્ક ડિપોઝિટની માંગ.',
      howItWorks:
        'વીડિયો લાઇક કરવા કે પ્રોડક્ટ રેટ કરવા જેવા સરળ કામ માટે દરરોજ હજારો રૂપિયાનું વચન અપાય છે. WhatsApp કે Telegram પર લઈ જઈને શરૂઆતમાં નાની રકમ આપી વિશ્વાસ જીતે છે અને પછી મોટી રકમ ફસાવી દે છે.',
      exampleSegments: [
        { text: 'ભરતી ચાલુ છે! ઘરેથી ', flagged: false },
        { text: 'દરરોજ ₹3,000 થી ₹5,000 કમાઓ', flagged: true, reason: 'સામાન્ય કામ માટે અસામાન્ય રીતે ઊંચા પગારની લાલચ.' },
        { text: '. શરૂ કરવા ', flagged: false },
        { text: 'WhatsApp પર મેનેજરને મેસેજ કરો', flagged: true, reason: 'સત્તાવાર ભરતી પોર્ટલને બદલે ખાનગી ચેટ પર બોલાવવું.' },
        { text: '.', flagged: false },
      ],
      signs: [
        'સરળ ઓનલાઇન કામ માટે સામાન્ય કરતાં ઘણો વધારે પગાર',
        'રજિસ્ટ્રેશન ફી, તાલીમ કે સિક્યોરિટી ડિપોઝિટની માંગ',
        'વાતચીતને ખાનગી WhatsApp કે Telegram ગ્રુપમાં લઈ જવી',
      ],
      prevention: [
        'સાચી કંપનીઓ નોકરી આપવા કે કમાણી છોડાવવા માટે ક્યારેય પૈસા માંગતી નથી',
        'કંપનીની સત્તાવાર વેબસાઇટ પર જઈને ભરતીની જાતે ખાતરી કરો',
        'કમિશન કમાવા માટે “પ્રીપેડ ટાસ્ક” વૉલેટમાં પૈસા જમા ન કરો',
      ],
      ifTargeted: [
        'વધુ કોઈ પૈસા ન મોકલો, ભલે તેઓ જૂના પૈસા પાછા આપવાનું વચન આપે',
        'ચેટ, Telegram હેન્ડલ, રસીદ અને UPI ID પુરાવા તરીકે સાચવો',
        '1930 પર કૉલ કરો અને cybercrime.gov.in પર જાણ કરો',
      ],
    },
    {
      slug: 'investment-schemes',
      title: 'રોકાણ છેતરપિંડી',
      shortDesc: 'ચોક્કસ ઊંચા વળતરની ખાતરી જે કોઈ કાયદેસર રોકાણ આપી શકતું નથી.',
      howItWorks:
        'છેતરપિંડી કરનારા VIP ટ્રેડિંગ ગ્રુપમાં ઉમેરી નકલી નફો બતાવે છે. વિશ્વાસ જીતવા નાની રકમ ઉપાડવા દે છે, પછી મોટું રોકાણ કરાવી નકલી “ટેક્સ” કે “અનલૉક ફી” ના નામે પૈસા અટકાવી દે છે.',
      exampleSegments: [
        { text: 'અમારા VIP ટ્રેડિંગ ગ્રુપમાં જોડાઓ. ', flagged: false },
        { text: 'દર અઠવાડિયે 30% ખાતરીપૂર્વકનું વળતર', flagged: true, reason: 'કોઈ પણ કાયદેસર બજાર રોકાણ નિશ્ચિત વળતરની ખાતરી આપી શકતું નથી.' },
        { text: '. ', flagged: false },
        { text: 'મર્યાદિત સીટો, આજે જ રોકાણ કરો', flagged: true, reason: 'ચકાસણી ટાળવા માટે ખોટી ઉતાવળ.' },
        { text: '.', flagged: false },
      ],
      signs: [
        'ખાતરીપૂર્વક, જોખમ-મુક્ત કે અસાધારણ સાપ્તાહિક/માસિક નફાનું વચન',
        'સત્તાવાર એપ સ્ટોરની બહારથી APK કે અજાણી ટ્રેડિંગ એપ ડાઉનલોડ કરાવવી',
        'તમારા જ પૈસા ઉપાડવા માટે “ટેક્સ” કે “પ્રોસેસિંગ ફી” માંગવી',
      ],
      prevention: [
        'કોઈ પણ સાચું બજાર રોકાણ વળતરની ખાતરી આપી શકતું નથી',
        'રોકાણ સલાહકાર કે બ્રોકરની નોંધણી SEBI ની સત્તાવાર વેબસાઇટ પર તપાસો',
        'WhatsApp કે Telegram લિંક દ્વારા મોકલેલી ટ્રેડિંગ એપ ઇન્સ્ટોલ ન કરો',
      ],
      ifTargeted: [
        'અટવાયેલા પૈસા મેળવવા માટે વધુ કોઈ “ટેક્સ” કે ફી ન મોકલો',
        'એપ સ્ક્રીનશૉટ, ગ્રુપ વિગતો, બેંક UTR અને મેસેજ પુરાવા તરીકે સાચવો',
        'તરત 1930 પર કૉલ કરો અને cybercrime.gov.in પર ફરિયાદ નોંધાવો',
      ],
    },
    {
      slug: 'digital-arrest',
      title: 'ડિજિટલ અરેસ્ટ છેતરપિંડી',
      shortDesc: 'અધિકારી બનીને વીડિયો કૉલથી ડરાવવું. કોઈ એજન્સી વીડિયો દ્વારા ધરપકડ કરતી નથી.',
      howItWorks:
        'છેતરપિંડી કરનારા પોલીસ, CBI, કસ્ટમ્સ કે સાયબર સેલ અધિકારી બનીને પાર્સલ કે આધાર ગુના સાથે જોડાયેલા હોવાનું કહે છે. તેઓ પીડિતને વીડિયો કૉલ પર “ડિજિટલ અરેસ્ટ” માં એકલા રાખી કેસ પતાવવા પૈસા માંગે છે.',
      exampleSegments: [
        { text: 'આ સાયબર સેલ છે. તમારા પાર્સલમાં ગેરકાયદેસર વસ્તુઓ છે. તમે ', flagged: false },
        { text: 'ડિજિટલ અરેસ્ટ', flagged: true, reason: 'ભારતીય કાયદા અમલીકરણ વીડિયો કૉલ દ્વારા ધરપકડ કરતું નથી.' },
        { text: ' માં છો. ', flagged: false },
        { text: 'કૉલ કાપશો નહીં અને કોઈને કહેશો નહીં', flagged: true, reason: 'પરિવાર કે સાચી પોલીસ પાસેથી ખાતરી કરતાં રોકવા માટે.' },
        { text: '.', flagged: false },
      ],
      signs: [
        'WhatsApp કે Skype વીડિયો કૉલ પર “ધરપકડ” કે પૂછપરછ',
        'કૉલ ન કાપવા અને પરિવારના સભ્યો સાથે વાત ન કરવાનો કડક આદેશ',
        'નિર્દોષ સાબિત કરવા માટે “ચકાસણી” કે “RBI” ખાતામાં પૈસા મોકલવાની માંગ',
      ],
      prevention: [
        'કોઈ પણ સરકારી કે પોલીસ એજન્સી વીડિયો કૉલ પર ધરપકડ કે પૂછપરછ કરતી નથી',
        'સત્તાવાર એજન્સીઓ ક્યારેય નિર્દોષતા સાબિત કરવા પૈસા ટ્રાન્સફર કરવા કહેતી નથી',
        'શાંત રહો, કૉલ કાપો અને પરિવાર કે નજીકના પોલીસ સ્ટેશનમાં ખાતરી કરો',
      ],
      ifTargeted: [
        'કૉલ તરત બંધ કરો અને કોઈ પણ પૈસા ટ્રાન્સફર કરશો નહીં',
        'કૉલ કરનારના નંબર, વીડિયો કૉલ સ્ક્રીનશૉટ અને મોકલેલી બેંક વિગતો સાચવો',
        'તરત 1930 અને cybercrime.gov.in પર જાણ કરો',
      ],
    },
    {
      slug: 'phishing-websites',
      title: 'ફિશિંગ વેબસાઇટ્સ અને શંકાસ્પદ લિંક્સ',
      shortDesc: 'લોગિન, કાર્ડ કે ખાનગી વિગતો ચોરવા માટે બનાવેલા નકલી વેબ પેજ.',
      howItWorks:
        'મેસેજમાં ટૂંકી કરેલી લિંક અથવા સાચી બેંક, કુરિયર, વીજળી બોર્ડ કે સરકારી પોર્ટલ જેવું દેખાતું સરનામું હોય છે. પેજ ખોલીને વિગતો ભરતાં જ તે હુમલાખોરો સુધી પહોંચી જાય છે.',
      exampleSegments: [
        { text: 'તમારું પાર્સલ રોકાયેલું છે. ₹25 કસ્ટમ્સ ફી ભરો: ', flagged: false },
        { text: 'indiapost-redelivery.top/pay', flagged: true, reason: 'સત્તાવાર ટપાલ સેવા જેવું દેખાતું શંકાસ્પદ ડોમેન.' },
        { text: '.', flagged: false },
      ],
      signs: [
        'બ્રાન્ડ નામની ખોટી જોડણી, વધારાના હાઇફન અથવા .top, .xyz જેવા અસામાન્ય અંતિમ ભાગ',
        'સત્તાવાર લાગતા મેસેજમાં bit.ly કે tinyurl જેવી ટૂંકી લિંક્સ',
        'દંડ કે પાર્સલ રદ થવાથી બચવા નાની ફી ભરવાનો અણધાર્યો મેસેજ',
      ],
      prevention: [
        'લિંક ખોલતા પહેલાં ScamRakshak માં તપાસો—અચકાસાયેલ લિંક ક્યારેય ન ખોલો',
        'બેંક, કુરિયર અને સરકારી સાઇટ્સનું સત્તાવાર સરનામું જાતે ટાઇપ કરીને ખોલો',
        '“કોઈ જાણીતો ખતરો મળ્યો નથી” એટલે સંપૂર્ણ સુરક્ષા નહીં—સાવધ રહો',
      ],
      ifTargeted: [
        'કોઈ વિગતો ભર્યા વિના પેજ તરત બંધ કરો અને મેસેજના સ્ક્રીનશૉટ સાચવો',
        'જો કાર્ડ વિગતો કે પાસવર્ડ નાખ્યા હોય, તો તરત બેંકને કૉલ કરો અને પાસવર્ડ બદલો',
        'નાણાકીય નુકસાન કે માહિતી જાહેર થઈ હોય તો તરત 1930 પર કૉલ કરો',
      ],
    },
  ],
}

export function getScamsData(lang = 'en') {
  return SCAMS_BY_LANG[lang] || SCAMS_BY_LANG.en
}

export const SCAMS_DATA = SCAMS_BY_LANG.en