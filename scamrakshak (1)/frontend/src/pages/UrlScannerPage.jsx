import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { AlertTriangle } from 'lucide-react'
import { scanUrl } from '../api/urlApi'
import { validateUrlInput } from '../utils/validators'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'
import ScanErrorBox from '../components/ScanErrorBox'
import UrlResultView from '../components/UrlResultView'
import ServiceCapabilityNotice from '../components/ServiceCapabilityNotice'

const SAMPLE_URLS = [
  'http://sbi-kyc-update.in/verify',
  'https://bit.ly/3xKyc9',
  'http://185.23.77.10/login',
  'https://www.irctc.co.in',
]

export default function UrlScannerPage() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const u = t.urlScanner
  const urlInputRef = useRef(null)

  const [urlInput, setUrlInput] = useState('')
  const [validationError, setValidationError] = useState(null)
  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState(null)
  const [result, setResult] = useState(null)

  const handleClear = () => {
    setUrlInput('')
    setValidationError(null)
    setApiError(null)
    setResult(null)
    urlInputRef.current?.focus()
  }

  const runUrlCheck = async () => {
    const check = validateUrlInput(urlInput, lang)
    if (!check.valid) {
      setValidationError(check.error)
      urlInputRef.current?.focus()
      return
    }

    setValidationError(null)
    setApiError(null)
    setResult(null)
    setLoading(true)

    try {
      const scanResult = await scanUrl({ url: check.normalized })
      setResult(scanResult)
    } catch (err) {
      setApiError(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    runUrlCheck()
  }

  return (
    <div>
      <p className="text-[14.5px] text-muted">
        <Link to="/dashboard" className="underline underline-offset-4 hover:text-ink">
          {t.nav.dashboard}
        </Link>{' '}
        / {u.crumb}
      </p>

      <h1 className="font-display font-medium text-[clamp(30px,4.6vw,60px)] tracking-[-0.04em] mt-2">
        {u.title}
      </h1>

      <ServiceCapabilityNotice scanner="url" />

      <div className="grid lg:grid-cols-[minmax(0,8fr)_minmax(0,4fr)] gap-8 lg:gap-14 mt-7">
        <div className="min-w-0">
          <div
            role="note"
            className="flex items-start gap-3 bg-amber/20 border-l-4 border-amber px-4 py-3.5 font-semibold text-ink text-[15px] sm:text-[15.5px]"
          >
            <AlertTriangle className="w-5 h-5 text-amber-text shrink-0 mt-0.5" aria-hidden="true" />
            <span>{u.warning}</span>
          </div>

          <form onSubmit={handleSubmit} noValidate className="mt-6 flex flex-wrap gap-3">
            <label htmlFor="url-scanner-input" className="sr-only">
              {u.ariaInput}
            </label>
            <input
              id="url-scanner-input"
              ref={urlInputRef}
              type="text"
              inputMode="url"
              autoComplete="off"
              spellCheck={false}
              value={urlInput}
              onChange={(e) => {
                setUrlInput(e.target.value)
                if (validationError) setValidationError(null)
              }}
              aria-invalid={Boolean(validationError)}
              aria-describedby={validationError ? 'url-validation-error' : undefined}
              placeholder={u.placeholder}
              className={`w-full sm:flex-1 sm:min-w-[240px] min-h-[56px] px-4 border-2 rounded bg-surface text-ink font-sans font-medium text-[16.5px] sm:text-[18px] ${
                validationError ? 'border-coral' : 'border-ink'
              }`}
            />

            <button
              type="submit"
              disabled={loading}
              className="w-full sm:w-auto min-h-[56px] px-7 rounded bg-forest border-2 border-forest text-white font-semibold text-[16px] cursor-pointer hover:opacity-95 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? u.submitting : u.submit}
            </button>

            {urlInput && (
              <button
                type="button"
                onClick={handleClear}
                className="w-full sm:w-auto min-h-[56px] px-5 rounded border-2 border-ink text-ink font-semibold cursor-pointer hover:bg-surface"
              >
                {u.clear}
              </button>
            )}
          </form>

          {validationError && (
            <p
              id="url-validation-error"
              role="alert"
              className="mt-3 border-l-[3px] border-coral pl-3.5 py-1 text-coral-text font-semibold text-[15px]"
            >
              {validationError}
            </p>
          )}

          <div className="mt-5 flex flex-wrap items-center gap-2 text-[14.5px]">
            <span className="text-muted">{u.samplesLabel}</span>
            {SAMPLE_URLS.map((urlValue, idx) => (
              <button
                key={urlValue}
                type="button"
                onClick={() => {
                  setUrlInput(urlValue)
                  setValidationError(null)
                  setApiError(null)
                  setResult(null)
                }}
                className="min-h-[42px] px-3.5 border border-line rounded bg-surface text-ink font-medium hover:border-ink cursor-pointer"
              >
                {u.sampleLabels[idx]}
              </button>
            ))}
          </div>

          <div className="mt-6 flex flex-wrap gap-x-5 gap-y-2 text-[14px] text-muted">
            <span className="inline-flex items-center gap-2">
              <i className="w-3 h-3 rounded-xs bg-coral inline-block" aria-hidden="true" />
              {u.legend.malicious}
            </span>
            <span className="inline-flex items-center gap-2">
              <i className="w-3 h-3 rounded-xs bg-amber inline-block" aria-hidden="true" />
              {u.legend.suspicious}
            </span>
            <span className="inline-flex items-center gap-2">
              <i className="w-3 h-3 rounded-xs bg-forest inline-block" aria-hidden="true" />
              {u.legend.clean}
            </span>
            <span className="inline-flex items-center gap-2">
              <i className="w-3 h-3 rounded-xs bg-[#CBD3CE] inline-block" aria-hidden="true" />
              {u.legend.unverified}
            </span>
          </div>

          {loading && (
            <div
              role="status"
              aria-live="polite"
              className="mt-7 border-t-2 border-ink pt-4 space-y-2 text-[15.5px]"
            >
              <p className="font-semibold text-ink">{u.loadingTitle}</p>
              <p className="text-muted text-[14.5px]">{u.loadingDesc}</p>
            </div>
          )}

          <ScanErrorBox error={apiError} onRetry={runUrlCheck} />

          <UrlResultView result={result} onReset={handleClear} />
        </div>

        <aside className="border-l-[3px] border-teal pl-5 self-start">
          <h2 className="font-display font-bold text-[20px] mb-2.5">{u.sideTitle}</h2>
          <ul className="pl-5 text-muted text-[15.5px] space-y-2 list-disc">
            {u.sideItems.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </aside>
      </div>
    </div>
  )
}