import { apiRequest, ApiError } from './client'

const VALID_RISK_LEVELS = ['low', 'medium', 'high']

/**
 * Validates and normalizes a backend message or screenshot scan response.
 * Throws ApiError if `success === false` or required risk/OCR fields are missing/malformed.
 */
export function normalizeScanResult(data, fallbackText = '', expectedScanType = 'message') {
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    throw new ApiError('Invalid analysis result received from the server.', {
      code: 'INVALID_RESPONSE',
    })
  }

  if (data.success === false) {
    const reason =
      (typeof data.error === 'string' && data.error) ||
      (typeof data.detail === 'string' && data.detail) ||
      (typeof data.message === 'string' && data.message) ||
      'Analysis failed on the server.'
    throw new ApiError(reason, {
      code: 'ANALYSIS_FAILED',
      details: data,
    })
  }

  const rawScore = data.risk_score
  const hasValidScore =
    typeof rawScore === 'number' &&
    Number.isFinite(rawScore) &&
    rawScore >= 0 &&
    rawScore <= 100

  const normalizedLevel =
    typeof data.risk_level === 'string' ? data.risk_level.trim().toLowerCase() : null
  const hasValidLevel = normalizedLevel && VALID_RISK_LEVELS.includes(normalizedLevel)

  const extractedOcr =
    typeof data.extracted_text === 'string'
      ? data.extracted_text
      : typeof data.ocr_text === 'string'
        ? data.ocr_text
        : null

  const ocrStatus = typeof data.ocr_status === 'string' ? data.ocr_status : null

  // Allow screenshot responses where OCR legitimately found no text (without inventing a score)
  const isEmptyOcrResponse =
    expectedScanType === 'screenshot' &&
    !hasValidScore &&
    !hasValidLevel &&
    (ocrStatus === 'no_text_detected' || extractedOcr !== null)

  if (!hasValidScore && !hasValidLevel && !isEmptyOcrResponse) {
    throw new ApiError(
      'The server response was missing a valid risk score or risk level.',
      { code: 'INVALID_RESPONSE', details: data }
    )
  }

  if (rawScore !== undefined && rawScore !== null && !hasValidScore) {
    throw new ApiError(
      'The server returned an invalid risk score outside the 0–100 range.',
      { code: 'INVALID_RESPONSE', details: data }
    )
  }

  const riskScore = hasValidScore ? Math.round(rawScore) : null

  return {
    success: true,
    scanType: typeof data.scan_type === 'string' ? data.scan_type : expectedScanType,
    submittedText:
      extractedOcr ?? (typeof data.text === 'string' ? data.text : fallbackText),
    riskScore,
    riskLevel: hasValidLevel ? normalizedLevel : null,
    classification: typeof data.classification === 'string' ? data.classification : null,
    category: typeof data.category === 'string' ? data.category : null,
    summary: typeof data.summary === 'string' ? data.summary : null,
    detectedIndicators: Array.isArray(data.detected_indicators) ? data.detected_indicators : [],
    highlightedPhrases: Array.isArray(data.highlighted_phrases) ? data.highlighted_phrases : [],
    explanation: data.explanation ?? null,
    safetyRecommendations: Array.isArray(data.safety_recommendations)
      ? data.safety_recommendations.filter((item) => typeof item === 'string' && item.trim())
      : [],
    language:
      typeof data.language === 'string'
        ? data.language
        : typeof data.detected_language === 'string'
          ? data.detected_language
          : null,
    modelStatus: data.model_status ?? null,
    limitations: typeof data.limitations === 'string' ? data.limitations : null,
    ocrText: extractedOcr,
    ocrStatus,
    detectedLanguage:
      typeof data.detected_language === 'string' ? data.detected_language : null,
    ocrOnly: isEmptyOcrResponse && !hasValidScore && !hasValidLevel,
  }
}

/**
 * Submits a suspicious text message for scam analysis.
 * Endpoint: POST /api/v1/scan/message
 */
export async function scanMessage({ text, language = 'auto', source = 'other' }) {
  const data = await apiRequest('/api/v1/scan/message', {
    method: 'POST',
    body: {
      text: text.trim(),
      language,
      source,
    },
    timeoutMs: 25000,
  })

  return normalizeScanResult(data, text.trim(), 'message')
}