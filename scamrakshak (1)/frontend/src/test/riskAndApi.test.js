import { describe, expect, it, vi } from 'vitest'
import { getRiskBand, normalizeUrlVerdict } from '../utils/risk'
import { apiRequest, ApiError } from '../api/client'
import { normalizeScanResult, scanMessage } from '../api/messageApi'
import { normalizeUrlResult, scanUrl } from '../api/urlApi'

describe('Risk score classification', () => {
  it('maps 0-29 to low, 30-69 to medium, 70-100 to high', () => {
    expect(getRiskBand(0)).toBe('low')
    expect(getRiskBand(29)).toBe('low')
    expect(getRiskBand(30)).toBe('medium')
    expect(getRiskBand(69)).toBe('medium')
    expect(getRiskBand(70)).toBe('high')
    expect(getRiskBand(100)).toBe('high')
  })

  it('falls back safely when score is absent', () => {
    expect(getRiskBand(null, 'MEDIUM')).toBe('medium')
    expect(getRiskBand(null, null)).toBe('unknown')
  })
})

describe('URL verification states', () => {
  it('maps backend verdicts into the four honest states', () => {
    expect(normalizeUrlVerdict('known_malicious')).toBe('known_malicious')
    expect(normalizeUrlVerdict('Known Malicious')).toBe('known_malicious')
    expect(normalizeUrlVerdict('suspicious')).toBe('suspicious')
    expect(normalizeUrlVerdict('no_known_threat')).toBe('no_known_threat')
    expect(normalizeUrlVerdict('No Known Threat Detected')).toBe('no_known_threat')
    expect(normalizeUrlVerdict('unable_to_verify')).toBe('unable_to_verify')
    expect(normalizeUrlVerdict('something_else')).toBe('unable_to_verify')
  })
})

describe('API response normalization and strict rejection of failures', () => {
  it('normalizes a valid message scan payload', () => {
    const out = normalizeScanResult(
      {
        success: true,
        risk_score: 87,
        risk_level: 'high',
        category: 'Banking phishing',
        summary: 'High risk banking scam detected.',
        highlighted_phrases: ['share the OTP'],
        detected_indicators: ['Asks for OTP'],
        safety_recommendations: ['Never disclose your OTP to anyone.'],
      },
      'Please share the OTP'
    )

    expect(out.success).toBe(true)
    expect(out.riskScore).toBe(87)
    expect(out.riskLevel).toBe('high')
    expect(out.highlightedPhrases).toEqual(['share the OTP'])
  })

  it('CRITICAL: rejects success:false in message scan responses instead of treating them as valid scans', () => {
    expect(() =>
      normalizeScanResult({
        success: false,
        error: 'Model failed to classify input.',
        risk_score: 0,
      })
    ).toThrow(ApiError)
  })

  it('CRITICAL: rejects success:false in URL scan responses', () => {
    expect(() =>
      normalizeUrlResult({
        success: false,
        detail: 'Threat-intel lookup failed.',
        verification_status: 'unable_to_verify',
      })
    ).toThrow(ApiError)
  })

  it('rejects empty or malformed backend responses', () => {
    expect(() => normalizeScanResult({})).toThrow(ApiError)
    expect(() => normalizeScanResult(null)).toThrow(ApiError)
    expect(() => normalizeScanResult({ risk_score: 150 })).toThrow(ApiError)
    expect(() => normalizeScanResult({ risk_score: 'high' })).toThrow(ApiError)

    expect(() => normalizeUrlResult({})).toThrow(ApiError)
    expect(() => normalizeUrlResult([])).toThrow(ApiError)
  })

  it('allows OCR-only screenshot responses with no_text_detected without inventing a score', () => {
    const res = normalizeScanResult(
      {
        success: true,
        extracted_text: '',
        ocr_status: 'no_text_detected',
      },
      '',
      'screenshot'
    )
    expect(res.ocrOnly).toBe(true)
    expect(res.riskScore).toBeNull()
  })

  it('apiRequest throws ANALYSIS_FAILED when HTTP 200 contains success:false', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: async () => ({ success: false, detail: 'OCR engine crashed' }),
      })
    )

    await expect(scanMessage({ text: 'Verify your KYC now' })).rejects.toMatchObject({
      name: 'ApiError',
      code: 'ANALYSIS_FAILED',
      message: 'OCR engine crashed',
    })
  })

  it('apiRequest throws NETWORK_ERROR when backend is offline', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))

    await expect(scanUrl({ url: 'https://example.in' })).rejects.toMatchObject({
      name: 'ApiError',
      code: 'NETWORK_ERROR',
    })
  })

  it('apiRequest throws SERVER_ERROR on HTTP 500', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 500,
        headers: { get: () => 'application/json' },
        json: async () => ({ detail: 'Internal error' }),
      })
    )

    await expect(apiRequest('/api/v1/health')).rejects.toMatchObject({
      name: 'ApiError',
      code: 'SERVER_ERROR',
      status: 500,
    })
  })
})