import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { Image as ImageIcon, Trash2, Upload } from 'lucide-react'
import { scanScreenshot } from '../api/imageApi'
import { scanMessage } from '../api/messageApi'
import { validateImageFile, validateMessageInput } from '../utils/validators'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'
import ScanErrorBox from '../components/ScanErrorBox'
import ScanResultView from '../components/ScanResultView'
import ServiceCapabilityNotice from '../components/ServiceCapabilityNotice'

function formatBytes(bytes) {
  if (!bytes) return '0 KB'
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

export default function ScreenshotScannerPage() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const s = t.screenshotScanner
  const m = t.messageScanner
  const fileInputRef = useRef(null)
  const ocrTextareaRef = useRef(null)

  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [dragActive, setDragActive] = useState(false)
  const [language, setLanguage] = useState('auto')

  const [fileError, setFileError] = useState(null)
  const [loading, setLoading] = useState(false)
  const [reanalyzing, setReanalyzing] = useState(false)
  const [apiError, setApiError] = useState(null)

  const [ocrText, setOcrText] = useState('')
  const [hasOcrText, setHasOcrText] = useState(false)
  const [ocrStatus, setOcrStatus] = useState(null)
  const [lastAttemptMode, setLastAttemptMode] = useState('image')
  const [result, setResult] = useState(null)

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  const handleSelectedFile = (chosenFile) => {
    setFileError(null)
    setApiError(null)
    setResult(null)
    setOcrText('')
    setHasOcrText(false)
    setOcrStatus(null)

    const check = validateImageFile(chosenFile, lang)
    if (!check.valid) {
      setFileError(check.error)
      return
    }

    if (previewUrl) URL.revokeObjectURL(previewUrl)
    setFile(chosenFile)
    setPreviewUrl(URL.createObjectURL(chosenFile))
  }

  const handleRemoveImage = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl)
    setFile(null)
    setPreviewUrl(null)
    setFileError(null)
    setApiError(null)
    setOcrText('')
    setHasOcrText(false)
    setOcrStatus(null)
    setResult(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const handleAnalyzeImage = async () => {
    if (!file) return
    setFileError(null)
    setApiError(null)
    setResult(null)
    setLastAttemptMode('image')
    setLoading(true)

    try {
      const scanResult = await scanScreenshot({ file, language })
      const extracted = scanResult.ocrText || scanResult.submittedText || ''
      setOcrText(extracted)
      setHasOcrText(Boolean(extracted.trim()))
      setOcrStatus(scanResult.ocrStatus || (extracted ? 'completed' : 'no_text_detected'))
      setResult(scanResult.ocrOnly ? null : scanResult)
    } catch (err) {
      setApiError(err)
    } finally {
      setLoading(false)
    }
  }

  const handleReanalyzeEditedText = async () => {
    const check = validateMessageInput(ocrText, lang)
    if (!check.valid) {
      setFileError(check.error)
      ocrTextareaRef.current?.focus()
      return
    }

    setFileError(null)
    setApiError(null)
    setLastAttemptMode('text')
    setReanalyzing(true)

    try {
      const scanResult = await scanMessage({
        text: ocrText,
        language,
        source: 'screenshot',
      })
      setResult(scanResult)
    } catch (err) {
      setApiError(err)
    } finally {
      setReanalyzing(false)
    }
  }

  const currentStep = result ? 3 : ocrStatus ? 2 : loading || file ? 1 : 0

  return (
    <div>
      <p className="text-[14.5px] text-muted">
        <Link to="/dashboard" className="underline underline-offset-4 hover:text-ink">
          {t.nav.dashboard}
        </Link>{' '}
        / {s.crumb}
      </p>

      <h1 className="font-display font-medium text-[clamp(30px,4.6vw,60px)] tracking-[-0.04em] mt-2">
        {s.title}
      </h1>

      <ServiceCapabilityNotice scanner="screenshot" />

      <div className="grid lg:grid-cols-[minmax(0,8fr)_minmax(0,4fr)] gap-8 lg:gap-14 mt-7">
        <div className="min-w-0">
          <ol className="grid grid-cols-2 sm:grid-cols-4 gap-y-2 border-t-2 border-ink list-none p-0 text-[14px] sm:text-[14.5px] text-muted">
            {s.steps.map((label, idx) => (
              <li
                key={label}
                className={`pt-3 pr-2 ${idx <= currentStep ? 'text-ink font-bold' : ''}`}
              >
                <b className="font-display font-medium text-[18px] text-teal-link mr-1.5">
                  {idx + 1}
                </b>
                {label}
              </li>
            ))}
          </ol>

          {!file && (
            <div
              onDragOver={(e) => {
                e.preventDefault()
                setDragActive(true)
              }}
              onDragEnter={(e) => {
                e.preventDefault()
                setDragActive(true)
              }}
              onDragLeave={(e) => {
                e.preventDefault()
                setDragActive(false)
              }}
              onDrop={(e) => {
                e.preventDefault()
                setDragActive(false)
                const dropped = e.dataTransfer.files?.[0]
                if (dropped) handleSelectedFile(dropped)
              }}
              className={`mt-6 border-2 border-dashed border-ink rounded min-h-[260px] flex flex-col items-center justify-center gap-3.5 text-center p-6 sm:p-8 transition ${
                dragActive ? 'bg-lime/30 border-solid' : 'bg-surface'
              }`}
            >
              <ImageIcon className="w-10 h-10 text-ink" aria-hidden="true" />
              <b className="font-display font-medium text-[clamp(22px,3vw,36px)] leading-tight tracking-[-0.03em]">
                {s.dropTitle}
              </b>
              <span className="text-muted text-[15px]">{s.dropSub}</span>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/png,image/jpeg,image/webp"
                aria-label={s.chooseBtn}
                onChange={(e) => {
                  const chosen = e.target.files?.[0]
                  if (chosen) handleSelectedFile(chosen)
                }}
                className="sr-only"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="inline-flex items-center gap-2 min-h-[48px] px-5 rounded border-2 border-ink text-ink font-semibold text-[15.5px] cursor-pointer hover:bg-lime/30"
              >
                <Upload className="w-4 h-4" aria-hidden="true" />
                {s.chooseBtn}
              </button>
            </div>
          )}

          {fileError && (
            <p
              id="shot-validation-error"
              role="alert"
              className="mt-4 border-l-[3px] border-coral pl-3.5 py-1 text-coral-text font-semibold text-[15px]"
            >
              {fileError}
            </p>
          )}

          {file && (
            <div className="mt-6 space-y-6">
              <div className="grid md:grid-cols-[minmax(0,5fr)_minmax(0,6fr)] gap-5 items-start">
                <div>
                  <div className="relative bg-forest rounded p-4 flex items-center justify-center min-h-[240px] overflow-hidden">
                    {loading && <span className="scan-sweep-line" aria-hidden="true" />}
                    {previewUrl && (
                      <img
                        src={previewUrl}
                        alt={file.name}
                        className="max-w-full max-h-[380px] rounded-xs block"
                      />
                    )}
                  </div>

                  <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-[14px]">
                    <div className="min-w-0">
                      <p className="font-semibold text-ink truncate">{file.name}</p>
                      <p className="text-muted">{formatBytes(file.size)}</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <input
                        ref={fileInputRef}
                        type="file"
                        accept="image/png,image/jpeg,image/webp"
                        aria-label={s.replace}
                        onChange={(e) => {
                          const chosen = e.target.files?.[0]
                          if (chosen) handleSelectedFile(chosen)
                        }}
                        className="sr-only"
                      />
                      <button
                        type="button"
                        onClick={() => fileInputRef.current?.click()}
                        className="font-semibold text-teal-link underline underline-offset-4 cursor-pointer min-h-[44px] inline-flex items-center"
                      >
                        {s.replace}
                      </button>
                      <button
                        type="button"
                        onClick={handleRemoveImage}
                        className="inline-flex items-center gap-1 font-semibold text-coral-text underline underline-offset-4 cursor-pointer min-h-[44px]"
                      >
                        <Trash2 className="w-4 h-4" aria-hidden="true" />
                        {s.remove}
                      </button>
                    </div>
                  </div>
                </div>

                <div className="space-y-4 min-w-0">
                  <div>
                    <label htmlFor="ocr-lang" className="block font-semibold text-[14.5px] mb-1.5">
                      {s.langLabel}
                    </label>
                    <select
                      id="ocr-lang"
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

                  <button
                    type="button"
                    onClick={handleAnalyzeImage}
                    disabled={loading || reanalyzing}
                    className="w-full min-h-[52px] px-5 rounded bg-forest border-2 border-forest text-white font-semibold text-[16px] cursor-pointer hover:opacity-95 disabled:opacity-50"
                  >
                    {loading ? s.submitting : s.submit}
                  </button>

                  {ocrStatus && (
                    <p className="text-[14px] text-muted" role="status" aria-live="polite">
                      {s.ocrStatusLabel} <strong className="text-ink">{ocrStatus}</strong>
                    </p>
                  )}

                  {(hasOcrText || ocrStatus === 'no_text_detected') && (
                    <div>
                      <label htmlFor="ocr-extracted" className="block font-semibold text-[15px] mb-1.5">
                        {s.extractedLabel}
                      </label>
                      <div className="border-2 border-ink rounded bg-surface">
                        <textarea
                          id="ocr-extracted"
                          ref={ocrTextareaRef}
                          value={ocrText}
                          onChange={(e) => {
                            setOcrText(e.target.value)
                            if (fileError) setFileError(null)
                          }}
                          aria-invalid={Boolean(fileError)}
                          aria-describedby={fileError ? 'shot-validation-error' : undefined}
                          placeholder={s.extractedPlaceholder}
                          className="block w-full min-h-[170px] p-3.5 bg-transparent text-ink text-[16px] leading-relaxed resize-y focus:outline-none"
                        />
                        <div className="px-3.5 py-2 border-t border-line text-[13px] text-muted">
                          {s.extractedHint}
                        </div>
                      </div>
                      <button
                        type="button"
                        onClick={handleReanalyzeEditedText}
                        disabled={reanalyzing || loading}
                        className="mt-3 min-h-[48px] px-5 rounded border-2 border-ink text-ink font-semibold cursor-pointer hover:bg-surface disabled:opacity-50"
                      >
                        {reanalyzing ? s.reanalyzing : s.reanalyze}
                      </button>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          <ScanErrorBox
            error={apiError}
            onRetry={lastAttemptMode === 'text' ? handleReanalyzeEditedText : handleAnalyzeImage}
          />

          <ScanResultView
            result={result}
            onReset={handleRemoveImage}
            scanAgainLabel={s.scanAgain}
          />
        </div>

        <aside className="border-l-[3px] border-teal pl-5 self-start">
          <h2 className="font-display font-bold text-[20px] mb-2.5">{s.sideTitle}</h2>
          <ul className="pl-5 text-muted text-[15.5px] space-y-2 list-disc">
            {s.sideItems.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </aside>
      </div>
    </div>
  )
}