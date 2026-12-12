import { useState } from 'react'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

/**
 * Splits `text` into plain and highlighted segments based on phrases returned by the backend.
 * Handles both string arrays (["share OTP"]) and object arrays ([{ phrase, text, severity, reason }]).
 */
function buildTargets(highlightedPhrases) {
  if (!Array.isArray(highlightedPhrases) || highlightedPhrases.length === 0) return []

  return highlightedPhrases
    .map((item, idx) => {
      if (typeof item === 'string') {
        return { phrase: item.trim(), severity: 'high', reason: null, index: idx }
      }
      if (item && typeof item === 'object') {
        const phrase = (item.phrase || item.text || item.match || '').trim()
        return {
          phrase,
          severity: String(item.severity || item.level || 'high').toLowerCase(),
          reason: item.reason || item.explanation || null,
          index: idx,
        }
      }
      return null
    })
    .filter((t) => t && t.phrase.length > 0)
    .sort((a, b) => b.phrase.length - a.phrase.length)
}

function buildSegments(text, targets) {
  if (!text) return []
  if (targets.length === 0) return [{ text, highlight: null }]

  const lowerText = text.toLowerCase()
  const ranges = []

  targets.forEach((target) => {
    const lowerPhrase = target.phrase.toLowerCase()
    let searchFrom = 0
    while (searchFrom < lowerText.length) {
      const foundAt = lowerText.indexOf(lowerPhrase, searchFrom)
      if (foundAt === -1) break
      const endAt = foundAt + target.phrase.length
      const overlaps = ranges.some((r) => foundAt < r.end && endAt > r.start)
      if (!overlaps) {
        ranges.push({ start: foundAt, end: endAt, target })
      }
      searchFrom = endAt
    }
  })

  ranges.sort((a, b) => a.start - b.start)

  const segments = []
  let cursor = 0
  ranges.forEach((range) => {
    if (range.start > cursor) {
      segments.push({ text: text.slice(cursor, range.start), highlight: null })
    }
    segments.push({
      text: text.slice(range.start, range.end),
      highlight: range.target,
    })
    cursor = range.end
  })
  if (cursor < text.length) {
    segments.push({ text: text.slice(cursor), highlight: null })
  }

  return segments
}

export default function AnnotatedMessage({
  text,
  highlightedPhrases = [],
  activeHighlight = null,
  onSelectHighlight,
}) {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang].results
  const [pinnedHighlight, setPinnedHighlight] = useState(null)

  const targets = buildTargets(highlightedPhrases)
  const segments = buildSegments(text, targets)

  const effectiveHighlight = activeHighlight || pinnedHighlight
  const matchedTarget = effectiveHighlight
    ? targets.find(
        (item) => item.phrase.toLowerCase() === effectiveHighlight.toLowerCase()
      )
    : null

  const handleTogglePhrase = (phrase) => {
    const isSame = pinnedHighlight?.toLowerCase() === phrase.toLowerCase()
    const next = isSame ? null : phrase
    setPinnedHighlight(next)
    onSelectHighlight?.(next)
  }

  return (
    <div className="bg-forest text-[#EAF1EC] rounded-md p-5 sm:p-8">
      <p className="text-[13.5px] text-[#B7CEC8] mb-3">
        {targets.length > 0 ? t.annotatedHintFlagged : t.annotatedHintPlain}
      </p>

      <p className="text-[17.5px] sm:text-[18.5px] leading-[1.95] whitespace-pre-wrap break-words">
        {segments.map((seg, i) => {
          if (!seg.highlight) {
            return <span key={i}>{seg.text}</span>
          }

          const isMedium = seg.highlight.severity === 'medium'
          const isActive =
            effectiveHighlight &&
            effectiveHighlight.toLowerCase() === seg.highlight.phrase.toLowerCase()

          return (
            <button
              key={i}
              type="button"
              aria-pressed={Boolean(isActive)}
              onClick={() => handleTogglePhrase(seg.highlight.phrase)}
              onFocus={() => onSelectHighlight?.(seg.highlight.phrase)}
              onMouseEnter={() => onSelectHighlight?.(seg.highlight.phrase)}
              onMouseLeave={() => onSelectHighlight?.(pinnedHighlight)}
              className={`inline text-left px-1.5 py-0.5 rounded-xs font-semibold mx-0.5 cursor-pointer transition align-baseline ${
                isMedium
                  ? 'bg-amber text-amber-ink'
                  : 'bg-coral text-coral-ink'
              } ${isActive ? 'ring-2 ring-lime' : ''}`}
            >
              {seg.text}
            </button>
          )
        })}
      </p>

      {matchedTarget && (
        <div
          role="region"
          aria-live="polite"
          className="mt-5 pt-4 border-t border-[#EAF1EC]/20 flex items-start gap-3"
        >
          <span
            className={`mt-1.5 w-3 h-3 rounded-full shrink-0 ${
              matchedTarget.severity === 'medium' ? 'bg-amber' : 'bg-coral'
            }`}
            aria-hidden="true"
          />
          <div className="min-w-0">
            <p className="font-semibold text-[15px] text-white break-words">
              {t.selectedReasonPrefix} “{matchedTarget.phrase}”
            </p>
            <p className="text-[14.5px] text-[#C9DAD5] mt-0.5">
              {matchedTarget.reason || t.defaultPhraseReason}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}