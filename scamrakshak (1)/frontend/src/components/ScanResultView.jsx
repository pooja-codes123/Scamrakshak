import { useState } from 'react'
import { Link } from 'react-router-dom'
import AnnotatedMessage from './AnnotatedMessage'
import { getRiskBand } from '../utils/risk'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

const BAND_STYLES = {
  high: {
    bgClass: 'bg-coral text-coral-ink',
    scoreClass: 'text-coral-ink',
    dividerClass: 'border-coral-ink/25',
  },
  medium: {
    bgClass: 'bg-amber text-amber-ink',
    scoreClass: 'text-amber-ink',
    dividerClass: 'border-amber-ink/25',
  },
  low: {
    bgClass: 'bg-forest text-[#EAF1EC]',
    scoreClass: 'text-lime',
    dividerClass: 'border-[#EAF1EC]/20',
  },
  unknown: {
    bgClass: 'bg-[#CBD3CE] text-ink',
    scoreClass: 'text-ink',
    dividerClass: 'border-ink/20',
  },
}

function formatModelStatusLines(modelStatus, rText) {
  if (!modelStatus) return []
  if (typeof modelStatus === 'string') return [modelStatus]
  if (typeof modelStatus !== 'object') return []

  const lines = []
  if (modelStatus.ml_status === 'available') {
    lines.push(rText.mlActiveLabel)
  } else if (modelStatus.ml_status === 'skipped_non_latin') {
    lines.push(rText.mlSkippedLabel)
  } else if (modelStatus.ml_status === 'skipped_hinglish_unvalidated') {
    lines.push(rText.mlSkippedHinglishLabel)
  } else if (modelStatus.ml_status) {
    lines.push(rText.mlUnavailableLabel)
  }

  if (modelStatus.rule_engine === 'active') {
    lines.push(rText.rulesActiveLabel)
  }

  if (modelStatus.ocr_engine === 'tesseract') {
    const packs = Array.isArray(modelStatus.ocr_languages_used)
      ? modelStatus.ocr_languages_used.join(', ')
      : ''
    lines.push(packs ? `${rText.ocrUsedPrefix} (${packs})` : rText.ocrUsedPrefix)
  }

  return lines
}

export default function ScanResultView({ result, onReset, scanAgainLabel }) {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const rText = t.results
  const [highlightState, setHighlightState] = useState({ resultRef: null, phrase: null })
  const activeHighlight = highlightState.resultRef === result ? highlightState.phrase : null
  const setActiveHighlight = (phrase) => setHighlightState({ resultRef: result, phrase })

  if (!result) return null

  const band = getRiskBand(result.riskScore, result.riskLevel)
  const style = BAND_STYLES[band]
  const bandCopy = rText.bands[band]
  const hasScore = typeof result.riskScore === 'number'

  const fallbackActions = [
    t.safetyRules.preserve,
    t.safetyRules.otp,
    t.safetyRules.kyc,
  ]
  const actions =
    result.safetyRecommendations.length > 0 ? result.safetyRecommendations : fallbackActions
  const statusLines = formatModelStatusLines(result.modelStatus, rText)

  const displayLanguage = result.language
    ? rText.languageNames?.[String(result.language).toLowerCase()] || result.language
    : null

  const renderActionsBlock = () => (
    <section className="mt-8">
      <h3 className="font-display font-bold text-[22px] mb-2">
        {band === 'high' ? rText.doFirst : rText.safetyTitle}
      </h3>
      <ol className="border-t-2 border-ink list-none p-0">
        {actions.map((action, idx) => (
          <li
            key={idx}
            className="grid grid-cols-[34px_minmax(0,1fr)] gap-3 py-4 border-b border-line items-start"
          >
            <span className="font-display font-bold text-[18px] text-coral-text">
              {idx + 1}
            </span>
            <span className="text-[16px] text-ink break-words">{action}</span>
          </li>
        ))}
      </ol>
    </section>
  )

  return (
    <div className="mt-6 space-y-8">
      <p role="status" aria-live="polite" className="sr-only">
        {bandCopy.label}
        {hasScore ? `: ${result.riskScore} / 100.` : '.'}{' '}
        {result.summary || bandCopy.defaultSummary}
      </p>

      {/* 1. Full-Bleed Band Header + Score Rail */}
      <section className={`rounded-md p-5 sm:p-10 ${style.bgClass}`}>
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <p className="font-display font-bold text-[22px]">{bandCopy.label}</p>
          {(result.category || result.classification) && (
            <p className="text-[15px] font-semibold opacity-90">
              {result.category || result.classification}
            </p>
          )}
        </div>

        <div className="mt-4 flex items-baseline gap-2.5">
          <span
            className={`font-display font-medium text-[clamp(56px,11vw,108px)] leading-none tracking-[-0.05em] ${style.scoreClass}`}
          >
            {hasScore ? result.riskScore : '—'}
          </span>
          {hasScore && (
            <span className="font-display text-[22px] opacity-80">/ 100</span>
          )}
        </div>

        {hasScore && (
          <div className="mt-5" aria-label={`${bandCopy.label}: ${result.riskScore} / 100`}>
            <div className="relative h-3.5 rounded-full overflow-hidden flex border border-black/15 bg-white/30">
              <div className="h-full bg-teal" style={{ width: '30%' }} />
              <div className="h-full bg-amber" style={{ width: '40%' }} />
              <div className="h-full bg-coral" style={{ width: '30%' }} />
              <div
                className="absolute top-0 bottom-0 w-1.5 bg-white border border-ink rounded-xs"
                style={{
                  left: `clamp(0px, calc(${result.riskScore}% - 3px), calc(100% - 6px))`,
                }}
              />
            </div>
            <div className="mt-2 flex justify-between gap-1 text-[11.5px] sm:text-[12.5px] font-semibold opacity-85">
              {rText.rail.map((marker) => (
                <span key={marker}>{marker}</span>
              ))}
            </div>
          </div>
        )}

        <p className={`mt-6 pt-4 border-t text-[14px] max-w-[60ch] ${style.dividerClass}`}>
          {result.limitations || t.disclaimer}
        </p>
      </section>

      {/* 2. Summary Headline */}
      <div>
        <h2 className="font-display font-medium text-[clamp(24px,3.5vw,38px)] leading-[1.15] tracking-[-0.03em]">
          {result.summary || bandCopy.defaultSummary}
        </h2>
      </div>

      {band === 'high' && renderActionsBlock()}

      <div className="flex flex-wrap gap-3">
        {onReset && (
          <button
            type="button"
            onClick={onReset}
            className="inline-flex items-center justify-center min-h-[52px] px-6 rounded bg-forest border-2 border-forest text-white font-semibold cursor-pointer hover:opacity-95"
          >
            {scanAgainLabel || t.messageScanner.scanAgain}
          </button>
        )}
        <Link
          to="/help"
          className="inline-flex items-center justify-center min-h-[52px] px-6 rounded border-2 border-ink text-ink font-semibold no-underline hover:bg-surface"
        >
          {rText.getHelp}
        </Link>
      </div>

      {result.submittedText && (
        <section>
          <h3 className="font-display font-bold text-[22px] mb-3">
            {rText.annotatedTitle}
          </h3>
          <AnnotatedMessage
            key={`${result.scanType || 'scan'}-${result.riskScore ?? 'na'}-${result.submittedText}`}
            text={result.submittedText}
            highlightedPhrases={result.highlightedPhrases}
            activeHighlight={activeHighlight}
            onSelectHighlight={setActiveHighlight}
          />
        </section>
      )}

      <section>
        <h3 className="font-display font-bold text-[22px] mb-2">
          {rText.whatFoundTitle}
        </h3>
        {result.detectedIndicators.length > 0 ? (
          <ul className="border-t-2 border-ink list-none p-0">
            {result.detectedIndicators.map((indicator, idx) => {
              const isObj = indicator && typeof indicator === 'object'
              const title = isObj
                ? indicator.title || indicator.name || indicator.indicator || rText.defaultIndicatorTitle
                : String(indicator)
              const desc = isObj ? indicator.description || indicator.reason || indicator.detail : null
              const rawSev = isObj && indicator.severity ? String(indicator.severity).toLowerCase() : null
              const sevLabel = rawSev ? rText.severityLabels?.[rawSev] || rawSev : null
              const matchPhrase = isObj ? indicator.phrase || indicator.match : null

              return (
                <li
                  key={idx}
                  onMouseEnter={() => matchPhrase && setActiveHighlight(matchPhrase)}
                  onMouseLeave={() => matchPhrase && setActiveHighlight(null)}
                  className="py-4 border-b border-line flex items-start justify-between gap-4"
                >
                  <div className="flex items-start gap-3 min-w-0">
                    <span
                      className={`w-3 h-3 rounded-full mt-1.5 shrink-0 ${
                        band === 'low'
                          ? 'bg-teal'
                          : band === 'medium'
                            ? 'bg-amber'
                            : 'bg-coral'
                      }`}
                      aria-hidden="true"
                    />
                    <div className="min-w-0">
                      {matchPhrase ? (
                        <button
                          type="button"
                          onFocus={() => setActiveHighlight(matchPhrase)}
                          onBlur={() => setActiveHighlight(null)}
                          onClick={() => setActiveHighlight(matchPhrase)}
                          className="text-left font-semibold text-[16.5px] text-ink underline decoration-line underline-offset-4 hover:decoration-ink cursor-pointer"
                        >
                          {title}
                        </button>
                      ) : (
                        <p className="font-semibold text-[16.5px] text-ink">{title}</p>
                      )}
                      {desc && <p className="text-[14.5px] text-muted mt-0.5">{desc}</p>}
                    </div>
                  </div>
                  {sevLabel && (
                    <span className="text-[13.5px] font-semibold text-muted shrink-0">
                      {sevLabel}
                    </span>
                  )}
                </li>
              )
            })}
          </ul>
        ) : (
          <p className="border-t-2 border-ink pt-4 text-muted">
            {rText.noIndicators}
          </p>
        )}
      </section>

      {band !== 'high' && renderActionsBlock()}

      {(result.explanation || statusLines.length > 0 || displayLanguage) && (
        <section>
          <h3 className="font-display font-bold text-[22px] mb-3">
            {rText.howReachedTitle}
          </h3>
          <div className="grid md:grid-cols-3 gap-4">
            {result.explanation && (
              <div className="md:col-span-2 bg-surface border border-line rounded p-5">
                <p className="text-[13px] font-bold uppercase tracking-wider text-muted">
                  {rText.explanationTitle}
                </p>
                {typeof result.explanation === 'string' ? (
                  <p className="mt-2 text-[15.5px] text-ink">{result.explanation}</p>
                ) : (
                  <div className="mt-2 space-y-2 text-[15px] text-ink">
                    {result.explanation.ai_explanation && (
                      <p>
                        <strong>{rText.aiClassifier} </strong>
                        {result.explanation.ai_explanation}
                      </p>
                    )}
                    {result.explanation.rule_explanation && (
                      <p>
                        <strong>{rText.ruleEngine} </strong>
                        {result.explanation.rule_explanation}
                      </p>
                    )}
                    {!result.explanation.ai_explanation &&
                      !result.explanation.rule_explanation &&
                      result.explanation.summary && <p>{result.explanation.summary}</p>}
                  </div>
                )}
              </div>
            )}

            {(statusLines.length > 0 || displayLanguage) && (
              <div className="bg-surface border border-line rounded p-5">
                <p className="text-[13px] font-bold uppercase tracking-wider text-muted">
                  {rText.metadataTitle}
                </p>
                <dl className="mt-2 space-y-2.5 text-[14.5px]">
                  {displayLanguage && (
                    <div>
                      <dt className="text-muted">{rText.languageLabel}</dt>
                      <dd className="font-semibold text-ink">{displayLanguage}</dd>
                    </div>
                  )}
                  {statusLines.length > 0 && (
                    <div>
                      <dt className="text-muted">{rText.modelStatusLabel}</dt>
                      <dd className="mt-1 space-y-1 text-ink font-medium">
                        {statusLines.map((line, i) => (
                          <span key={i} className="block">
                            {line}
                          </span>
                        ))}
                      </dd>
                    </div>
                  )}
                </dl>
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  )
}