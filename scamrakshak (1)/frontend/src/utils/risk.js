/**
 * Official ScamRakshak risk thresholds:
 * 0-29  -> low
 * 30-69 -> medium
 * 70-100 -> high
 */
export function getRiskBand(score, fallbackLevel = null) {
  if (typeof score === 'number' && !Number.isNaN(score)) {
    if (score >= 70) return 'high'
    if (score >= 30) return 'medium'
    return 'low'
  }
  if (fallbackLevel) {
    const normalized = String(fallbackLevel).toLowerCase()
    if (['high', 'medium', 'low'].includes(normalized)) {
      return normalized
    }
  }
  return 'unknown'
}

/**
 * Normalizes backend URL verdict strings into one of four honest states.
 */
export function normalizeUrlVerdict(rawVerdict) {
  const v = String(rawVerdict || '')
    .toLowerCase()
    .trim()

  if (v.includes('malicious') || v === 'known_malicious') return 'known_malicious'
  if (v.includes('suspicious')) return 'suspicious'
  if (v.includes('no known threat') || v === 'no_known_threat' || v === 'clean') {
    return 'no_known_threat'
  }
  return 'unable_to_verify'
}