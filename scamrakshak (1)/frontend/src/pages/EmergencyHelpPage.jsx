import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

const HELP_COPY = {
  en: {
    crumb: 'Emergency help',
    bigBtn: 'Larger text',
    h1: 'Think you’ve been scammed? Act now.',
    sub: 'Call the national cybercrime helpline and your bank straight away. The sooner you report, the better.',
    call: 'Call 1930',
    portal: 'Open reporting portal',
    stepsHeading: 'Do these in order',
    steps: [
      [
        'Contact your bank or payment app immediately',
        'Use the customer-care number printed on your card or inside your official banking app. Ask them to flag or freeze compromised accounts/cards.',
      ],
      [
        'Call 1930',
        'India’s national helpline for reporting financial cyber fraud immediately.',
      ],
      [
        'Report on the official portal',
        'Submit a detailed complaint at cybercrime.gov.in.',
      ],
      [
        'Preserve your evidence',
        'Do not delete suspicious messages, call logs, payment receipts, or screenshots. Keep them ready for investigation.',
      ],
      [
        'Never disclose OTPs, PINs, or passwords to anyone',
        'Never share codes or credentials with anyone claiming they can recover your money, including callers posing as bank or cyber-cell staff.',
      ],
    ],
    readyHeading: 'Keep these ready',
    checklist: [
      'Transaction ID or UTR number',
      'Date, time and exact amount',
      'Receiving bank account or UPI ID',
      'Screenshots of messages and the caller’s phone number',
    ],
    counter: '{m} of {n} ready',
    disclaimer:
      'ScamRakshak provides official contacts and general guidance. It cannot block transactions, freeze accounts, or recover stolen money.',
  },
  hi: {
    crumb: 'आपातकालीन मदद',
    bigBtn: 'बड़े अक्षर',
    h1: 'लगता है ठगी हुई है? अभी कदम उठाएं।',
    sub: 'तुरंत राष्ट्रीय साइबर अपराध हेल्पलाइन और अपने बैंक को फ़ोन करें। जितनी जल्दी रिपोर्ट करेंगे, उतना बेहतर।',
    call: '1930 पर कॉल करें',
    portal: 'रिपोर्टिंग पोर्टल खोलें',
    stepsHeading: 'यह क्रम से करें',
    steps: [
      [
        'तुरंत अपने बैंक या पेमेंट ऐप से संपर्क करें',
        'अपने कार्ड पर छपे नंबर या आधिकारिक ऐप का उपयोग करें और प्रभावित खाते/कार्ड को तुरंत चिह्नित या ब्लॉक करने को कहें।',
      ],
      [
        '1930 पर कॉल करें',
        'वित्तीय साइबर धोखाधड़ी की तुरंत रिपोर्ट करने के लिए राष्ट्रीय हेल्पलाइन।',
      ],
      [
        'आधिकारिक पोर्टल पर शिकायत दर्ज करें',
        'cybercrime.gov.in पर पूरी जानकारी के साथ शिकायत दर्ज करें।',
      ],
      [
        'अपने सबूत सुरक्षित रखें',
        'संदिग्ध संदेश, कॉल लॉग, लेन-देन रसीद या स्क्रीनशॉट न मिटाएं। इन्हें जाँच के लिए सुरक्षित रखें।',
      ],
      [
        'किसी को भी OTP, PIN या पासवर्ड न बताएं',
        'पैसे वापस दिलाने का दावा करने वाले किसी भी व्यक्ति को—चाहे वह बैंक या साइबर सेल का कर्मचारी होने का दावा करे—अपना ओटीपी या पिन न दें।',
      ],
    ],
    readyHeading: 'ये जानकारी तैयार रखें',
    checklist: [
      'लेन-देन आईडी (Transaction ID) या UTR नंबर',
      'तारीख, समय और सटीक राशि',
      'पैसे पाने वाला बैंक खाता या UPI आईडी',
      'संदेशों के स्क्रीनशॉट और कॉल करने वाले का नंबर',
    ],
    counter: '{n} में से {m} तैयार',
    disclaimer:
      'ScamRakshak केवल आधिकारिक संपर्क और सामान्य मार्गदर्शन देता है। यह भुगतान रोक नहीं सकता और न ही चोरी हुए पैसे वापस दिला सकता।',
  },
  gu: {
    crumb: 'કટોકટી મદદ',
    bigBtn: 'મોટા અક્ષર',
    h1: 'લાગે છે કે છેતરપિંડી થઈ છે? હમણાં જ પગલાં લો.',
    sub: 'તરત જ રાષ્ટ્રીય સાયબર ક્રાઇમ હેલ્પલાઇન અને તમારી બેંકને ફોન કરો. જેટલી વહેલી જાણ કરશો, તેટલું સારું.',
    call: '1930 પર કૉલ કરો',
    portal: 'રિપોર્ટિંગ પોર્ટલ ખોલો',
    stepsHeading: 'આ ક્રમમાં કરો',
    steps: [
      [
        'તરત જ તમારી બેંક કે પેમેન્ટ એપનો સંપર્ક કરો',
        'તમારા કાર્ડ પર છપાયેલા નંબર અથવા સત્તાવાર એપનો ઉપયોગ કરો અને અસરગ્રસ્ત ખાતું કે કાર્ડ બ્લૉક કરવા જણાવો.',
      ],
      [
        '1930 પર કૉલ કરો',
        'નાણાકીય સાયબર છેતરપિંડીની તાત્કાલિક જાણ કરવા માટેની રાષ્ટ્રીય હેલ્પલાઇન.',
      ],
      [
        'અધિકૃત પોર્ટલ પર જાણ કરો',
        'cybercrime.gov.in પર વિગતવાર ફરિયાદ નોંધાવો.',
      ],
      [
        'તમારા પુરાવા સાચવી રાખો',
        'શંકાસ્પદ મેસેજ, કૉલ લૉગ, ચુકવણીની રસીદ કે સ્ક્રીનશૉટ ડિલીટ કરશો નહીં.',
      ],
      [
        'કોઈને પણ OTP, PIN કે પાસવર્ડ આપશો નહીં',
        'પૈસા પાછા અપાવવાનો દાવો કરનાર કોઈને પણ—ભલે તે બેંક કે સાયબર સેલના કર્મચારી હોવાનો દાવો કરે—તમારો OTP કે PIN ન આપો.',
      ],
    ],
    readyHeading: 'આ વિગતો તૈયાર રાખો',
    checklist: [
      'ટ્રાન્ઝેક્શન ID અથવા UTR નંબર',
      'તારીખ, સમય અને ચોક્કસ રકમ',
      'પૈસા મેળવનાર બેંક ખાતું અથવા UPI ID',
      'મેસેજના સ્ક્રીનશૉટ અને કૉલ કરનારનો ફોન નંબર',
    ],
    counter: '{n} માંથી {m} તૈયાર',
    disclaimer:
      'ScamRakshak માત્ર સત્તાવાર સંપર્કો અને માર્ગદર્શન આપે છે. તે ચૂકવણી અટકાવી શકતું નથી કે ગયેલા પૈસા પાછા અપાવી શકતું નથી.',
  },
}

export default function EmergencyHelpPage() {
  const { lang } = useLanguage()
  const nav = UI_TEXT[lang].nav
  const t = HELP_COPY[lang]
  const [largerText, setLargerText] = useState(false)
  const [checked, setChecked] = useState([false, false, false, false])

  const readyCount = checked.filter(Boolean).length
  const counterLabel = t.counter
    .replace('{m}', String(readyCount))
    .replace('{n}', String(t.checklist.length))

  const toggleItem = (idx) => {
    setChecked((prev) => prev.map((val, i) => (i === idx ? !val : val)))
  }

  return (
    <div className={largerText ? 'text-[19px] sm:text-[20px]' : ''}>
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <p className="text-[14.5px] text-muted">
          <Link to="/dashboard" className="underline underline-offset-4 hover:text-ink">
            {nav.dashboard}
          </Link>{' '}
          / {t.crumb}
        </p>

        <button
          type="button"
          aria-pressed={largerText}
          onClick={() => setLargerText((v) => !v)}
          className={`inline-flex items-center min-h-[44px] px-4 rounded border-2 font-semibold text-[15px] cursor-pointer ${
            largerText
              ? 'bg-forest border-forest text-white'
              : 'bg-transparent border-ink text-ink hover:bg-surface'
          }`}
        >
          {t.bigBtn}
        </button>
      </div>

      {/* Loud Coral 1930 Hero Banner */}
      <section className="bg-coral text-coral-ink rounded-md p-5 sm:p-10 lg:p-14 grid md:grid-cols-[minmax(0,6fr)_minmax(0,5fr)] gap-6 items-end">
        <div
          className="font-display font-medium text-[clamp(80px,18vw,220px)] leading-[0.82] tracking-[-0.07em]"
          aria-label="1930"
        >
          1930
        </div>

        <div className="min-w-0">
          <h1 className="font-display font-medium text-[clamp(24px,3.2vw,40px)] leading-[1.12] tracking-[-0.03em]">
            {t.h1}
          </h1>
          <p className="mt-3 max-w-[44ch]">{t.sub}</p>

          <div className="mt-6 flex flex-wrap gap-3">
            <a
              href="tel:1930"
              className="flex-1 min-w-[160px] inline-flex items-center justify-center min-h-[54px] px-5 rounded bg-coral-ink border-2 border-coral-ink text-white font-semibold no-underline hover:opacity-90 text-center"
            >
              {t.call}
            </a>
            <a
              href="https://cybercrime.gov.in/"
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 min-w-[160px] inline-flex items-center justify-center min-h-[54px] px-5 rounded bg-transparent border-2 border-coral-ink text-coral-ink font-bold no-underline hover:bg-coral-ink/10 text-center"
            >
              {t.portal}
            </a>
          </div>
        </div>
      </section>

      {/* Numbered Steps + Evidence Checklist */}
      <div className="mt-10 lg:mt-14 grid lg:grid-cols-[minmax(0,7fr)_minmax(0,4fr)] gap-8 lg:gap-14">
        <div className="min-w-0">
          <h2 className="font-display font-bold text-[1.3em]">{t.stepsHeading}</h2>
          <ol className="mt-3 border-t-2 border-ink list-none p-0">
            {t.steps.map(([title, desc], idx) => (
              <li
                key={idx}
                className="grid grid-cols-[40px_minmax(0,1fr)] sm:grid-cols-[46px_minmax(0,1fr)] gap-3 py-5 border-b border-line items-start"
              >
                <span className="font-display font-medium text-[32px] sm:text-[34px] leading-none text-coral-text">
                  {idx + 1}
                </span>
                <div className="min-w-0">
                  <b className="block font-display font-medium text-[1.3em] leading-snug tracking-[-0.02em]">
                    {title}
                  </b>
                  <span className="block text-muted mt-1">{desc}</span>
                </div>
              </li>
            ))}
          </ol>

          <p className="mt-7 border-l-4 border-amber pl-4 py-1.5 max-w-[64ch] text-ink font-medium">
            {t.disclaimer}
          </p>
        </div>

        <aside className="border-2 border-ink rounded-md p-5 sm:p-6 self-start lg:sticky lg:top-6 bg-surface">
          <h2 className="font-display font-bold text-[1.25em] mb-2">
            {t.readyHeading}
          </h2>
          <div>
            {t.checklist.map((label, idx) => (
              <label
                key={idx}
                className="flex items-start gap-3 py-3 border-b border-line last:border-b-0 min-h-[48px] cursor-pointer"
              >
                <input
                  type="checkbox"
                  checked={checked[idx]}
                  onChange={() => toggleItem(idx)}
                  className="w-6 h-6 mt-0.5 accent-forest shrink-0 cursor-pointer"
                />
                <span>{label}</span>
              </label>
            ))}
          </div>
          <p className="mt-3 text-[0.9em] font-semibold text-muted" aria-live="polite">
            {counterLabel}
          </p>
        </aside>
      </div>
    </div>
  )
}