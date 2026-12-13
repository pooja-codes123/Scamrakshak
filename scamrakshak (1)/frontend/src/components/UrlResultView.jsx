import { Link } from 'react-router-dom'
import { normalizeUrlVerdict } from '../utils/risk'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

const VERDICT_CLASSES = {
  known_malicious: 'bg-coral text-coral-ink',
  suspicious: 'bg-amber text-amber-ink',
  no_known_threat: 'bg-forest text-[#EAF1EC]',
  unable_to_verify: 'bg-[#CBD3CE] text-ink',
}

export default function UrlResultView({ result, onReset }) {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]
  const uText = t.urlResults

  if (!result) return null

  const verdictKey = normalizeUrlVerdict(result.verificationStatus)
  const boxClass = VERDICT_CLASSES[verdictKey]
  const copy = uText.verdicts[verdictKey]

  return (
    <div className="mt-7 space-y-6">
      {/* Four-state Verdict Banner */}
      <section className={`rounded-md p-5 sm:p-9 ${boxClass}`}>
        <h2 className="font-display font-medium text-[clamp(28px,5vw,56px)] leading-[1.04] tracking-[-0.04em]">
          {copy.title}
        </h2>
        <p className="mt-3 max-w-[56ch] text-[16.5px]">
          {result.summary || copy.desc}
        </p>

        {/* Plain-text display of inspected URL (never rendered as a clickable link) */}
        <div className="mt-5 font-sans font-semibold text-[clamp(15px,2.2vw,22px)] break-all bg-black/10 px-4 py-3 rounded">
          {result.normalizedUrl || result.submittedUrl}
        </div>

        <p className="mt-3 text-[13.5px] font-semibold opacity-90">
          {uText.destinationSafeNote}
        </p>
      </section>

      {/* URL Indicators */}
      {result.urlIndicators.length > 0 && (
        <section>
          <h3 className="font-display font-bold text-[20px] mb-2">
            {uText.indicatorsTitle}
          </h3>
          <ul className="border-t-2 border-ink list-none p-0">
            {result.urlIndicators.map((item, idx) => {
              const isObj = item && typeof item === 'object'
              const label = isObj ? item.label || item.name || item.title : String(item)
              const value = isObj ? item.value || item.status || item.description : null
              return (
                <li
                  key={idx}
                  className="grid grid-cols-[minmax(0,1fr)_auto] gap-3 py-3 border-b border-line text-[15.5px]"
                >
                  <span className="break-words">{label}</span>
                  {value && <strong className="text-ink text-right">{String(value)}</strong>}
                </li>
              )
            })}
          </ul>
        </section>
      )}

      {/* Threat Intelligence Provider Results */}
      {result.threatProviders.length > 0 && (
        <section>
          <h3 className="font-display font-bold text-[20px] mb-2">
            {uText.providersTitle}
          </h3>
          <ul className="border-t-2 border-ink list-none p-0">
            {result.threatProviders.map((prov, idx) => {
              const isObj = prov && typeof prov === 'object'
              const name = isObj ? prov.provider || prov.name : String(prov)
              const status = isObj ? prov.status || prov.result : uText.checkedLabel
              return (
                <li
                  key={idx}
                  className="grid grid-cols-[minmax(0,1fr)_auto] gap-3 py-3 border-b border-line text-[15.5px]"
                >
                  <span>{name}</span>
                  <strong className="text-right break-words">{String(status)}</strong>
                </li>
              )
            })}
          </ul>
        </section>
      )}

      {/* Backend Explanation (renders static inspection + threat intel details transparently) */}
      {result.explanation && (
        <section className="bg-surface border border-line rounded p-5">
          <h3 className="font-display font-bold text-[18px] mb-2">
            {uText.explanationTitle}
          </h3>
          {typeof result.explanation === 'string' ? (
            <p className="text-[15.5px] text-ink">{result.explanation}</p>
          ) : (
            <div className="space-y-2 text-[15.5px] text-ink">
              {result.explanation.rule_explanation && (
                <p>
                  <strong>{uText.staticLabel} </strong>
                  {result.explanation.rule_explanation}
                </p>
              )}
              {result.explanation.ai_explanation && (
                <p>
                  <strong>{uText.threatIntelLabel} </strong>
                  {result.explanation.ai_explanation}
                </p>
              )}
              {!result.explanation.rule_explanation &&
                !result.explanation.ai_explanation &&
                result.explanation.summary && <p>{result.explanation.summary}</p>}
            </div>
          )}
        </section>
      )}

      {/* Safety Recommendations */}
      <section>
        <h3 className="font-display font-bold text-[20px] mb-2">
          {uText.safetyTitle}
        </h3>
        <ul className="border-t-2 border-ink list-none p-0">
          {(result.safetyRecommendations.length > 0
            ? result.safetyRecommendations
            : [t.safetyRules.preserve, t.safetyRules.kyc]
          ).map((rec, idx) => (
            <li key={idx} className="py-3 border-b border-line text-[15.5px]">
              {rec}
            </li>
          ))}
        </ul>
      </section>

      <div className="flex flex-wrap gap-3 pt-2">
        {onReset && (
          <button
            type="button"
            onClick={onReset}
            className="inline-flex items-center justify-center min-h-[52px] px-6 rounded bg-forest border-2 border-forest text-white font-semibold cursor-pointer hover:opacity-95"
          >
            {uText.checkAnother}
          </button>
        )}
        <Link
          to="/help"
          className="inline-flex items-center justify-center min-h-[52px] px-6 rounded border-2 border-ink text-ink font-semibold no-underline hover:bg-surface"
        >
          {uText.emergencyHelp}
        </Link>
      </div>

      <p className="text-[13.5px] text-muted">
        {result.limitations || t.disclaimer}
      </p>
    </div>
  )
}