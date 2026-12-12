import { useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { scanMessage } from '../api/messageApi'
import { MAX_MESSAGE_LENGTH, validateMessageInput } from '../utils/validators'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'
import ScanErrorBox from '../components/ScanErrorBox'
import ScanResultView from '../components/ScanResultView'

const SAMPLE_TEXTS = [
  {
    source: 'sms',
    text: 'Dear customer, your SBI account will be blocked today. Update KYC immediately at sbi-kyc-update.in/verify and share the OTP you receive.',
  },
  {
    source: 'whatsapp',
    text: 'Hi, we are hiring for part-time online work. Earn ₹3,000 to ₹5,000 daily by rating products from home. Message our manager on WhatsApp to start today.',
  },
  {
    source: 'sms',
    text: 'Payment request of ₹4,999 from Rahul S. Enter your UPI PIN to receive the money in your account.',
  },
  {
    source: 'sms',
    text: 'प्रिय ग्राहक, आपका बैंक खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें और अपना ओटीपी बताएं।',
  },
]

export default function MessageScannerPage() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const m = t.messageScanner
  const location = useLocation()
  const textareaRef = useRef(null)

  const [text, setText] = useState(() =>
    typeof location.state?.prefillText === 'string' ? location.state.prefillText : ''
  )
  const [language, setLanguage] = useState('auto')
  const [source, setSource] = useState('whatsapp')
  const [validationError, setValidationError] = useState(null)
  const [clipboardNotice, setClipboardNotice] = useState(null)

  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState(null)
  const [result, setResult] = useState(null)

  const handlePaste = async () => {
    setClipboardNotice(null)
    try {
      const clip = await navigator.clipboard.readText()
      if (clip) {
        setText(clip)
        setValidationError(null)
      } else {
        setClipboardNotice(m.clipEmpty)
      }
    } catch {
      setClipboardNotice(m.clipBlocked)
      textareaRef.current?.focus()
    }
  }

  const handleClear = () => {
    setText('')
    setValidationError(null)
    setClipboardNotice(null)
    setApiError(null)
    setResult(null)
    textareaRef.current?.focus()
  }

  const runAnalysis = async () => {
    const check = validateMessageInput(text, lang)
    if (!check.valid) {
      setValidationError(check.error)
      return
    }

    setValidationError(null)
    setApiError(null)
    setResult(null)
    setLoading(true)

    try {
      const scanResult = await scanMessage({ text, language, source })
      setResult(scanResult)
    } catch (err) {
      setApiError(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    runAnalysis()
  }

  return (
    <div>
      <p className="text-[14.5px] text-muted">
        <Link to="/dashboard" className="underline underline-offset-4 hover:text-ink">
          {t.nav.home}
        </Link>{' '}
        / {m.crumb}
      </p>

      <h1 className="font-display font-medium text-[clamp(30px,4.6vw,60px)] tracking-[-0.04em] mt-2">
        {m.title}
      </h1>

      <div className="grid lg:grid-cols-[minmax(0,8fr)_minmax(0,4fr)] gap-8 lg:gap-14 mt-7">
        {/* Left Main Scanner */}
        <div className="min-w-0">
          <form onSubmit={handleSubmit}>
            <div
              className={`relative border-2 rounded bg-surface overflow-hidden transition ${
                validationError
                  ? 'border-coral'
                  : 'border-ink focus-within:border-teal focus-within:ring-3 focus-within:ring-teal/25'
              }`}
            >
              {loading && <span className="scan-sweep-line" aria-hidden="true" />}

              <textarea
                ref={textareaRef}
                value={text}
                onChange={(e) => {
                  setText(e.target.value)
                  if (validationError) setValidationError(null)
                }}
                aria-label={m.title}
                aria-invalid={Boolean(validationError)}
                aria-describedby={validationError ? 'msg-validation-error' : undefined}
                placeholder={m.placeholder}
                className="block w-full min-h-[220px] sm:min-h-[290px] border-0 resize-y p-4 sm:p-5 bg-transparent text-ink text-[17.5px] sm:text-[18.5px] leading-[1.85] focus:outline-none"
              />

              <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 border-t border-line text-[14px] text-muted">
                <span>
                  {text.length} / {MAX_MESSAGE_LENGTH} {m.charsSuffix}
                </span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={handlePaste}
                    className="min-h-[44px] px-3 font-semibold text-teal-link underline underline-offset-4 cursor-pointer"
                  >
                    {m.paste}
                  </button>
                  <button
                    type="button"
                    onClick={handleClear}
                    className="min-h-[44px] px-3 font-semibold text-teal-link underline underline-offset-4 cursor-pointer"
                  >
                    {m.clear}
                  </button>
                </div>
              </div>
            </div>

            {clipboardNotice && (
              <p className="mt-2 text-[14px] text-muted">{clipboardNotice}</p>
            )}

            {validationError && (
              <p
                id="msg-validation-error"
                role="alert"
                className="mt-3 border-l-[3px] border-coral pl-3.5 py-1 text-coral-text font-semibold text-[15px]"
              >
                {validationError}
              </p>
            )}

            {/* Options + Submit */}
            <div className="mt-5 flex flex-wrap items-end gap-4">
              <div className="min-w-[160px] flex-1 sm:flex-none">
                <label htmlFor="msg-lang" className="block font-semibold text-[14.5px] mb-1.5">
                  {m.langLabel}
                </label>
                <select
                  id="msg-lang"
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="w-full min-h-[52px] px-3.5 border-2 border-ink rounded bg-surface text-ink font-medium text-[16px]"
                >
                  <option value="auto">{m.langOptions.auto}</option>
                  <option value="en">{m.langOptions.en}</option>
                  <option value="hi">{m.langOptions.hi}</option>
                  <option value="gu">{m.langOptions.gu}</option>
                </select>
              </div>

              <div className="min-w-[160px] flex-1 sm:flex-none">
                <label htmlFor="msg-src" className="block font-semibold text-[14.5px] mb-1.5">
                  {m.sourceLabel}
                </label>
                <select
                  id="msg-src"
                  value={source}
                  onChange={(e) => setSource(e.target.value)}
                  className="w-full min-h-[52px] px-3.5 border-2 border-ink rounded bg-surface text-ink font-medium text-[16px]"
                >
                  <option value="whatsapp">{m.sourceOptions.whatsapp}</option>
                  <option value="sms">{m.sourceOptions.sms}</option>
                  <option value="email">{m.sourceOptions.email}</option>
                  <option value="other">{m.sourceOptions.other}</option>
                </select>
              </div>

              <button
                type="submit"
                disabled={loading || text.trim().length === 0}
                className="w-full sm:w-auto min-h-[52px] px-7 rounded bg-forest border-2 border-forest text-white font-semibold text-[16px] cursor-pointer hover:opacity-95 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? m.submitting : m.submit}
              </button>
            </div>
          </form>

          {/* Insert sample wording into the input box */}
          <div className="mt-6 flex flex-wrap items-center gap-2 text-[14.5px]">
            <span className="text-muted">{m.samplesLabel}</span>
            {SAMPLE_TEXTS.map((sample, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => {
                  setText(sample.text)
                  setSource(sample.source)
                  setValidationError(null)
                  setApiError(null)
                  setResult(null)
                }}
                className="min-h-[42px] px-3.5 border border-line rounded bg-surface text-ink font-medium hover:border-ink cursor-pointer"
              >
                {m.sampleLabels[idx]}
              </button>
            ))}
          </div>

          {/* Loading State */}
          {loading && (
            <div
              role="status"
              aria-live="polite"
              className="mt-7 border-t-2 border-ink pt-4 space-y-2 text-[15.5px]"
            >
              <p className="font-semibold text-ink">{m.loadingTitle}</p>
              <p className="text-muted text-[14.5px]">{m.loadingDesc}</p>
            </div>
          )}

          {/* Error State */}
          <ScanErrorBox error={apiError} onRetry={runAnalysis} />

          {/* Real Result State */}
          <ScanResultView
            result={result}
            onReset={handleClear}
            scanAgainLabel={m.scanAgain}
          />
        </div>

        {/* Right Guidance Rail */}
        <aside className="border-l-[3px] border-teal pl-5 self-start space-y-7">
          <div>
            <h2 className="font-display font-bold text-[20px] mb-2.5">
              {m.sideBeforeTitle}
            </h2>
            <ul className="pl-5 text-muted text-[15.5px] space-y-2 list-disc">
              {m.sideBefore.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>

          <div>
            <h2 className="font-display font-bold text-[20px] mb-2.5">
              {m.sideGoodTitle}
            </h2>
            <ul className="pl-5 text-muted text-[15.5px] space-y-2 list-disc">
              {m.sideGood.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>
        </aside>
      </div>
    </div>
  )
}