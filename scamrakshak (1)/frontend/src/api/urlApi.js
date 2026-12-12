import { apiRequest, ApiError } from './client'

/**
 * Validates and normalizes a backend URL scan response.
 * Throws ApiError if `success === false` or verification_status/verdict is missing.
 */
export function normalizeUrlResult(data, submittedUrl = '') {
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    throw new ApiError('Invalid URL analysis response received from the server.', {
      code: 'INVALID_RESPONSE',
    })
  }

  if (data.success === false) {
    const reason =
      (typeof data.error === 'string' && data.error) ||
      (typeof data.detail === 'string' && data.detail) ||
      (typeof data.message === 'string' && data.message) ||
      'URL verification failed on the server.'
    throw new ApiError(reason, {
      code: 'ANALYSIS_FAILED',
      details: data,
    })
  }

  const rawStatus =
    typeof data.verification_status === 'string' && data.verification_status.trim()
      ? data.verification_status.trim()
      : typeof data.verdict === 'string' && data.verdict.trim()
        ? data.verdict.trim()
        : null

  if (!rawStatus) {
    throw new ApiError(
      'The server response was missing a URL verification verdict.',
      { code: 'INVALID_RESPONSE', details: data }
    )
  }

  const rawScore = data.risk_score
  const hasValidScore =
    typeof rawScore === 'number' &&
    Number.isFinite(rawScore) &&
    rawScore >= 0 &&
    rawScore <= 100

  return {
    success: true,
    scanType: 'url',
    submittedUrl: submittedUrl.trim(),
    normalizedUrl:
      typeof data.normalized_url === 'string' && data.normalized_url.trim()
        ? data.normalized_url.trim()
        : submittedUrl.trim(),
    verificationStatus: rawStatus,
    riskScore: hasValidScore ? Math.round(rawScore) : null,
    riskLevel:
      typeof data.risk_level === 'string' ? data.risk_level.toLowerCase() : null,
    category: typeof data.category === 'string' ? data.category : null,
    summary: typeof data.summary === 'string' ? data.summary : null,
    urlIndicators: Array.isArray(data.url_indicators)
      ? data.url_indicators
      : Array.isArray(data.detected_indicators)
        ? data.detected_indicators
        : [],
    threatProviders: Array.isArray(data.threat_intel)
      ? data.threat_intel
      : Array.isArray(data.providers)
        ? data.providers
        : [],
    explanation: data.explanation ?? null,
    safetyRecommendations: Array.isArray(data.safety_recommendations)
      ? data.safety_recommendations.filter((item) => typeof item === 'string' && item.trim())
      : [],
    modelStatus: data.model_status ?? null,
    limitations: typeof data.limitations === 'string' ? data.limitations : null,
  }
}

/**
 * Submits a URL to the backend for safe static & threat-list inspection.
 * Never opens or visits the URL from the browser.
 * Endpoint: POST /api/v1/scan/url
 */
export async function scanUrl({ url }) {
  const data = await apiRequest('/api/v1/scan/url', {
    method: 'POST',
    body: { url: url.trim() },
    timeoutMs: 20000,
  })

  return normalizeUrlResult(data, url)
}