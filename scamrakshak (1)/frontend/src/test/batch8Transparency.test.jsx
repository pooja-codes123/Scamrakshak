import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { LanguageProvider } from '../context/LanguageContext'
import BackendStatusBadge from '../components/BackendStatusBadge'
import ScanResultView from '../components/ScanResultView'
import UrlResultView from '../components/UrlResultView'
import LandingPage from '../pages/LandingPage'
import MessageScannerPage from '../pages/MessageScannerPage'
import ScreenshotScannerPage from '../pages/ScreenshotScannerPage'
import UrlScannerPage from '../pages/UrlScannerPage'
import { validateUrlInput } from '../utils/validators'

function renderWithProviders(ui) {
  return render(
    <MemoryRouter>
      <LanguageProvider>{ui}</LanguageProvider>
    </MemoryRouter>
  )
}

describe('Batch 8/9: URL validator sync with backend SSRF & host:port rules', () => {
  it('accepts host:port and obfuscated/IPv6 hosts so backend can flag them, while blocking unsafe schemes', () => {
    expect(validateUrlInput('example.com:8080/verify').valid).toBe(true)
    expect(validateUrlInput('http://2130706433/admin').valid).toBe(true)
    expect(validateUrlInput('http://0x7f000001/login').valid).toBe(true)
    expect(validateUrlInput('http://[::1]/status').valid).toBe(true)

    expect(validateUrlInput('ftp://example.com/file.zip').errorCode).toBe('URL_UNSAFE_SCHEME')
    expect(validateUrlInput('javascript:alert(1)').errorCode).toBe('URL_UNSAFE_SCHEME')
    expect(validateUrlInput('https://example.com/bad space').errorCode).toBe('URL_INVALID')
    expect(validateUrlInput('not-a-domain').errorCode).toBe('URL_INVALID')
  })
})

describe('Batch 8/9: ScanResultView human-readable detection transparency', () => {
  it('renders readable modelStatus labels instead of raw JSON', () => {
    renderWithProviders(
      <ScanResultView
        result={{
          success: true,
          scanType: 'screenshot',
          riskScore: 76,
          riskLevel: 'high',
          language: 'hi',
          submittedText: 'आपका खाता बंद हो जाएगा। ओटीपी बताएं।',
          highlightedPhrases: ['ओटीपी बताएं'],
          detectedIndicators: ['OTP request'],
          safetyRecommendations: ['Preserve screenshot as evidence.'],
          modelStatus: {
            ml_status: 'skipped_non_latin',
            rule_engine: 'active',
            ocr_engine: 'tesseract',
            ocr_languages_used: ['eng', 'hin'],
          },
        }}
      />
    )

    expect(screen.getByText(/ML classifier: Skipped for Hindi\/Gujarati/i)).toBeTruthy()
    expect(screen.getByText(/Fraud rule engine: Active/i)).toBeTruthy()
    expect(screen.getByText(/OCR: Tesseract \(eng, hin\)/i)).toBeTruthy()
    expect(screen.queryByText(/skipped_non_latin/)).toBeNull()
  })

  it('displays explicit Hinglish ML skip label when ml_status is skipped_hinglish_unvalidated', () => {
    renderWithProviders(
      <ScanResultView
        result={{
          success: true,
          scanType: 'message',
          riskScore: 77,
          riskLevel: 'high',
          language: 'hinglish',
          submittedText: 'Aapka bank khata band ho jayega. OTP batao.',
          highlightedPhrases: ['OTP batao'],
          detectedIndicators: [],
          safetyRecommendations: [],
          modelStatus: {
            ml_status: 'skipped_hinglish_unvalidated',
            rule_engine: 'active',
          },
        }}
      />
    )

    expect(screen.getByText(/ML classifier: Skipped for Hinglish \(rules active\)/i)).toBeTruthy()
  })
})

describe('Batch 8/9: UrlResultView full explanation transparency', () => {
  it('displays both static inspection and threat-intelligence explanations plus no-fetch note', () => {
    renderWithProviders(
      <UrlResultView
        result={{
          success: true,
          submittedUrl: 'http://sbi-kyc-update.in/verify',
          normalizedUrl: 'http://sbi-kyc-update.in/verify',
          verificationStatus: 'suspicious',
          urlIndicators: [{ label: 'Possible Brand Impersonation', value: "Contains 'sbi'" }],
          threatProviders: [{ provider: 'URLhaus (abuse.ch)', status: 'no_match' }],
          explanation: {
            rule_explanation: "Static inspection examined 'sbi-kyc-update.in' without opening it.",
            ai_explanation: 'Threat intelligence providers reached: URLhaus (abuse.ch).',
            summary: 'Suspicious URL structure detected.',
          },
          safetyRecommendations: [],
        }}
      />
    )

    expect(screen.getByText(/Page opened: No/i)).toBeTruthy()
    expect(screen.getByText(/Static inspection examined/i)).toBeTruthy()
    expect(screen.getByText(/Threat intelligence providers reached: URLhaus/i)).toBeTruthy()
  })
})

describe('Batch 3: Separated Backend Connectivity vs. Service Capability Notices', () => {
  it('shows general connectivity only in BackendStatusBadge and keeps OCR warnings off Message Scanner', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: async () => ({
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
        }),
      })
    )

    const { unmount } = renderWithProviders(<BackendStatusBadge />)
    await waitFor(() => {
      expect(screen.getByText('Analysis service connected')).toBeTruthy()
    })
    expect(screen.queryByText(/OCR unavailable/i)).toBeNull()
    unmount()

    const msgMount = renderWithProviders(<MessageScannerPage />)
    await waitFor(() => {
      expect(screen.queryByText(/Checking/i)).toBeNull()
    })
    expect(screen.queryByText(/Screenshot OCR is unavailable/i)).toBeNull()
    msgMount.unmount()

    const shotMount = renderWithProviders(<ScreenshotScannerPage />)
    await waitFor(() => {
      expect(screen.getByText(/Screenshot OCR is unavailable on this server/i)).toBeTruthy()
    })
    shotMount.unmount()

    renderWithProviders(<UrlScannerPage />)
    await waitFor(() => {
      expect(screen.getByText(/Static URL inspection is active/i)).toBeTruthy()
    })
  })

  it('shows offline state with Retry button when backend is unreachable', async () => {
    const fetchMock = vi
      .fn()
      .mockRejectedValueOnce(new TypeError('Failed to fetch'))
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: async () => ({
          success: true,
          status: 'healthy',
          model_status: 'loaded',
          services: { screenshot_ocr: 'available' },
        }),
      })
    vi.stubGlobal('fetch', fetchMock)

    renderWithProviders(<BackendStatusBadge />)
    await waitFor(() => {
      expect(screen.getByText('Analysis service offline')).toBeTruthy()
    })

    fireEvent.click(screen.getByRole('button', { name: /Retry/i }))
    await waitFor(() => {
      expect(screen.getByText('Analysis service connected')).toBeTruthy()
    })
  })
})

describe('Batch 8/9: LandingPage honest multilingual AI descriptions', () => {
  it('clearly states ML is English-only and skipped for Hindi, Gujarati, and Hinglish', () => {
    renderWithProviders(<LandingPage />)
    expect(screen.getByText('English ML text classifier')).toBeTruthy()
    expect(
      screen.getByText(/Intentionally skipped for Hindi, Gujarati, and unvalidated Hinglish/i)
    ).toBeTruthy()
  })
})