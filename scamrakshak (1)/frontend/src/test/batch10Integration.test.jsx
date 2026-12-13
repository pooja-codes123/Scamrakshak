import { afterEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { LanguageProvider } from '../context/LanguageContext'
import App from '../App'
import MessageScannerPage from '../pages/MessageScannerPage'
import ScreenshotScannerPage from '../pages/ScreenshotScannerPage'
import UrlScannerPage from '../pages/UrlScannerPage'

function renderWithProviders(ui, initialEntries = ['/']) {
  return render(
    <MemoryRouter initialEntries={initialEntries}>
      <LanguageProvider>{ui}</LanguageProvider>
    </MemoryRouter>
  )
}

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    headers: { get: () => 'application/json' },
    json: async () => payload,
  }
}

describe('Batch 10: All three scanners communicate correctly with backend APIs', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  it('submits MessageScannerPage to POST /api/v1/scan/message and renders ScanResultView', async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes('/api/v1/scan/message')) {
        return jsonResponse({
          success: true,
          scan_type: 'message',
          text: 'Your SBI account will be blocked today. Share OTP.',
          risk_score: 88,
          risk_level: 'high',
          category: 'OTP & Account Takeover',
          summary: 'High risk banking scam detected.',
          detected_indicators: [
            { title: 'Requests OTP', severity: 'high', phrase: 'Share OTP' },
          ],
          highlighted_phrases: [
            { phrase: 'Share OTP', severity: 'high', reason: 'Never share OTP.' },
          ],
          safety_recommendations: ['Call 1930 if you shared details.'],
          language: 'en',
          model_status: { ml_status: 'available', rule_engine: 'active' },
        })
      }
      return jsonResponse({ success: true, status: 'healthy', services: {} })
    })
    vi.stubGlobal('fetch', fetchMock)

    renderWithProviders(<MessageScannerPage />)

    const textarea = screen.getByLabelText('Paste the message you received.')
    fireEvent.change(textarea, {
      target: { value: 'Your SBI account will be blocked today. Share OTP.' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze message' }))

    await waitFor(() => {
      expect(screen.getByText('High risk')).toBeTruthy()
    })
    expect(screen.getByText('88')).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Share OTP' })).toBeTruthy()

    const scanCall = fetchMock.mock.calls.find(([url]) =>
      String(url).includes('/api/v1/scan/message')
    )
    expect(scanCall).toBeTruthy()
    const [, init] = scanCall
    expect(init.method).toBe('POST')
    expect(JSON.parse(init.body)).toEqual({
      text: 'Your SBI account will be blocked today. Share OTP.',
      language: 'auto',
      source: 'whatsapp',
    })
  })

  it('submits ScreenshotScannerPage to POST /api/v1/scan/image and re-analyzes edited OCR text', async () => {
    vi.stubGlobal('URL', {
      ...URL,
      createObjectURL: vi.fn(() => 'blob:mock-preview'),
      revokeObjectURL: vi.fn(),
    })

    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes('/api/v1/scan/image')) {
        return jsonResponse({
          success: true,
          scan_type: 'screenshot',
          text: 'Update KYC and share OTP now.',
          extracted_text: 'Update KYC and share OTP now.',
          ocr_text: 'Update KYC and share OTP now.',
          ocr_status: 'completed',
          ocr_languages_used: ['eng'],
          risk_score: 82,
          risk_level: 'high',
          summary: 'High risk screenshot scam.',
          detected_indicators: [],
          highlighted_phrases: [{ phrase: 'share OTP', severity: 'high', reason: 'OTP theft.' }],
          safety_recommendations: [],
          language: 'en',
          model_status: { ml_status: 'available', rule_engine: 'active', ocr_engine: 'tesseract' },
        })
      }
      if (String(url).includes('/api/v1/scan/message')) {
        return jsonResponse({
          success: true,
          scan_type: 'screenshot',
          text: 'Hey, meeting at 5 pm near college.',
          risk_score: 6,
          risk_level: 'low',
          summary: 'Low risk message.',
          detected_indicators: [],
          highlighted_phrases: [],
          safety_recommendations: [],
          language: 'en',
          model_status: { ml_status: 'available', rule_engine: 'active' },
        })
      }
      return jsonResponse({ success: true, status: 'healthy', services: {} })
    })
    vi.stubGlobal('fetch', fetchMock)

    const { container } = renderWithProviders(<ScreenshotScannerPage />)

    const fileInput = container.querySelector('input[type="file"]')
    const pngFile = new File(['png-bytes'], 'shot.png', { type: 'image/png' })
    fireEvent.change(fileInput, { target: { files: [pngFile] } })

    const ocrSelect = container.querySelector('#ocr-lang')
    const analyzeImageBtn = ocrSelect.parentElement.parentElement.querySelector('button[type="button"]')
    fireEvent.click(analyzeImageBtn)

    await waitFor(() => {
      expect(screen.getByText('High risk')).toBeTruthy()
    })
    expect(screen.getByText('82')).toBeTruthy()

    const imageCall = fetchMock.mock.calls.find(([url]) =>
      String(url).includes('/api/v1/scan/image')
    )
    expect(imageCall).toBeTruthy()
    expect(imageCall[1].method).toBe('POST')
    expect(imageCall[1].body).toBeInstanceOf(FormData)

    const ocrTextarea = container.querySelector('#ocr-extracted')
    expect(ocrTextarea.value).toBe('Update KYC and share OTP now.')
    fireEvent.change(ocrTextarea, {
      target: { value: 'Hey, meeting at 5 pm near college.' },
    })

    const reanalyzeBtn = ocrTextarea.closest('div').parentElement.querySelector('button[type="button"]')
    fireEvent.click(reanalyzeBtn)

    await waitFor(() => {
      expect(screen.getByText('Low risk')).toBeTruthy()
    })
    const reanalyzeCall = fetchMock.mock.calls.find(([url]) =>
      String(url).includes('/api/v1/scan/message')
    )
    expect(JSON.parse(reanalyzeCall[1].body)).toEqual({
      text: 'Hey, meeting at 5 pm near college.',
      language: 'auto',
      source: 'screenshot',
    })
  })

  it('submits UrlScannerPage to POST /api/v1/scan/url, renders safe plain-text result, and handles backend error', async () => {
    let urlCalls = 0
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes('/api/v1/scan/url')) {
        urlCalls += 1
        if (urlCalls === 1) {
          return jsonResponse({
            success: true,
            original_url: 'http://sbi-kyc-update.in/verify',
            normalized_url: 'http://sbi-kyc-update.in/verify',
            hostname: 'sbi-kyc-update.in',
            verification_status: 'suspicious',
            risk_score: 64,
            risk_level: 'medium',
            summary: 'Suspicious URL structure detected.',
            url_indicators: [{ label: 'Possible Brand Impersonation', value: 'sbi' }],
            threat_intel: [{ provider: 'URLhaus (abuse.ch)', status: 'no_match' }],
            safety_recommendations: ['Do not enter credentials.'],
          })
        }
        return jsonResponse({ success: false, error: 'Backend temporarily unavailable.' }, 503)
      }
      return jsonResponse({ success: true, status: 'healthy', services: {} })
    })
    vi.stubGlobal('fetch', fetchMock)

    renderWithProviders(<UrlScannerPage />)

    const input = screen.getByLabelText('Website link to check')
    fireEvent.change(input, { target: { value: 'http://sbi-kyc-update.in/verify' } })
    fireEvent.click(screen.getByRole('button', { name: 'Check link' }))

    await waitFor(() => {
      expect(screen.getByText('http://sbi-kyc-update.in/verify')).toBeTruthy()
    })
    expect(screen.getByText(/Page opened: No/i)).toBeTruthy()
    expect(screen.queryByRole('link', { name: /sbi-kyc-update/i })).toBeNull()

    // Second submission triggers backend 503 -> must show alert, never fake result
    fireEvent.click(screen.getByRole('button', { name: 'Check link' }))
    await waitFor(() => {
      expect(screen.getByRole('alert').textContent).toContain('Backend temporarily unavailable.')
    })
  })

  it('verifies end-to-end App health status and keeps OCR unavailability off Message Scanner', async () => {
    vi.stubGlobal('scrollTo', vi.fn())
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        jsonResponse({
          success: true,
          status: 'healthy',
          model_status: 'loaded',
          services: {
            api: 'available',
            message_scanner: 'available',
            screenshot_ocr: 'unavailable_tesseract_missing',
            ocr_languages_ready: 'none',
            url_scanner: 'available',
            url_threat_intel: 'configured',
          },
        })
      )
    )

    renderWithProviders(<App />, ['/'])

    fireEvent.click(screen.getByRole('link', { name: 'Scan' }))
    await waitFor(() => {
      expect(screen.getByText('Analysis service connected')).toBeTruthy()
    })

    fireEvent.click(screen.getByRole('link', { name: /Message Scanner/i }))
    expect(screen.queryByText(/Screenshot OCR is unavailable/i)).toBeNull()

    fireEvent.click(screen.getByRole('link', { name: 'Screenshot' }))
    await waitFor(() => {
      expect(screen.getByText(/Screenshot OCR is unavailable on this server/i)).toBeTruthy()
    })
  })
})