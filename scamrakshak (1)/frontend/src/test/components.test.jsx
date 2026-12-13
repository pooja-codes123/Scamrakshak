import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter, useNavigate } from 'react-router-dom'
import { LanguageProvider } from '../context/LanguageContext'
import { LANG_STORAGE_KEY } from '../context/languageStore'
import App from '../App'
import Navbar from '../components/Navbar'
import LanguageToggle from '../components/LanguageToggle'
import AnnotatedMessage from '../components/AnnotatedMessage'
import ScanResultView from '../components/ScanResultView'
import UrlResultView from '../components/UrlResultView'
import EmergencyHelpPage from '../pages/EmergencyHelpPage'

function renderWithProviders(ui, initialEntries = ['/']) {
  return render(
    <MemoryRouter initialEntries={initialEntries}>
      <LanguageProvider>{ui}</LanguageProvider>
    </MemoryRouter>
  )
}

function HistoryControls() {
  const navigate = useNavigate()
  return (
    <div>
      <button type="button" onClick={() => navigate(-1)}>
        Browser Back
      </button>
      <button type="button" onClick={() => navigate(1)}>
        Browser Forward
      </button>
    </div>
  )
}

describe('Navbar editorial navigation and mobile drawer', () => {
  it('renders Home, Scan, Awareness, Emergency links and points primary CTA to Scanner Dashboard', () => {
    renderWithProviders(<Navbar />)

    const desktopNav = screen.getByRole('navigation', { name: 'Primary navigation' })
    expect(desktopNav.textContent).toContain('Home')
    expect(desktopNav.textContent).toContain('Scan')
    expect(desktopNav.textContent).toContain('Awareness')
    expect(desktopNav.textContent).toContain('Emergency')

    const scanNavLink = screen.getByRole('link', { name: 'Scan' })
    expect(scanNavLink.getAttribute('href')).toBe('/dashboard')

    const ctaLinks = screen.getAllByRole('link', { name: /Start a scan/i })
    expect(ctaLinks[0].getAttribute('href')).toBe('/dashboard')
  })

  it('opens mobile drawer with hamburger, closes after clicking a link, and closes on Escape', () => {
    renderWithProviders(<Navbar />)

    const toggleBtn = screen.getByRole('button', { name: 'Open navigation menu' })
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('false')

    fireEvent.click(toggleBtn)
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('true')
    const mobileNav = screen.getByRole('navigation', { name: 'Mobile navigation' })
    expect(mobileNav).toBeTruthy()

    fireEvent.click(screen.getByRole('link', { name: 'Scam Awareness' }))
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('false')

    fireEvent.click(toggleBtn)
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('true')
    fireEvent.keyDown(window, { key: 'Escape' })
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('false')
  })
})

describe('Scanner Dashboard navigation regression suite (Batch 2)', () => {
  it('routes Landing "Scan" and primary CTA to Scanner Dashboard, then opens each individual scanner', () => {
    vi.stubGlobal('scrollTo', vi.fn())
    renderWithProviders(<App />, ['/'])

    // 1. Landing primary CTA ("Start a scan") opens Scanner Dashboard
    const landingCtas = screen.getAllByRole('link', { name: /Start a scan/i })
    fireEvent.click(landingCtas[landingCtas.length - 1])
    expect(screen.getByText(/What would you like to check\?/i)).toBeTruthy()
    expect(screen.getByRole('link', { name: /Message Scanner/i })).toBeTruthy()
    expect(screen.getByRole('link', { name: /Screenshot Scanner/i })).toBeTruthy()
    expect(screen.getByRole('link', { name: /URL Scanner/i })).toBeTruthy()

    // 2. Dashboard Message card opens Message Scanner
    fireEvent.click(screen.getByRole('link', { name: /Message Scanner/i }))
    expect(
      screen.getByRole('heading', { level: 1, name: /Paste the message you received\./i })
    ).toBeTruthy()

    // 3. Return to Dashboard via workspace/breadcrumb, then open Screenshot Scanner
    fireEvent.click(screen.getAllByRole('link', { name: 'Scanner Dashboard' })[0])
    expect(screen.getByText(/What would you like to check\?/i)).toBeTruthy()
    fireEvent.click(screen.getByRole('link', { name: /Screenshot Scanner/i }))
    expect(
      screen.getByRole('heading', { level: 1, name: /Upload a screenshot of the message\./i })
    ).toBeTruthy()

    // 4. Switch via workspace scanner tabs to URL Scanner and back
    fireEvent.click(screen.getByRole('link', { name: 'Link' }))
    expect(
      screen.getByRole('heading', { level: 1, name: /Check a link without opening it\./i })
    ).toBeTruthy()

    fireEvent.click(screen.getAllByRole('link', { name: 'Scanner Dashboard' })[0])
    fireEvent.click(screen.getByRole('link', { name: /URL Scanner/i }))
    expect(
      screen.getByRole('heading', { level: 1, name: /Check a link without opening it\./i })
    ).toBeTruthy()

    // 5. Navbar "Scan" link returns to Scanner Dashboard from any page
    fireEvent.click(screen.getByRole('link', { name: 'Awareness' }))
    expect(screen.getByText(/Know the trick before it works on you\./i)).toBeTruthy()
    fireEvent.click(screen.getByRole('link', { name: 'Scan' }))
    expect(screen.getByText(/What would you like to check\?/i)).toBeTruthy()
  })

  it('supports browser Back and Forward history across Dashboard and individual scanners', () => {
    vi.stubGlobal('scrollTo', vi.fn())
    renderWithProviders(
      <>
        <HistoryControls />
        <App />
      </>,
      ['/']
    )

    fireEvent.click(screen.getByRole('link', { name: 'Scan' }))
    expect(screen.getByText(/What would you like to check\?/i)).toBeTruthy()

    fireEvent.click(screen.getByRole('link', { name: /Message Scanner/i }))
    expect(
      screen.getByRole('heading', { level: 1, name: /Paste the message you received\./i })
    ).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: 'Browser Back' }))
    expect(screen.getByText(/What would you like to check\?/i)).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: 'Browser Forward' }))
    expect(
      screen.getByRole('heading', { level: 1, name: /Paste the message you received\./i })
    ).toBeTruthy()
  })

  it('mounts each individual scanner route cleanly on direct load / page refresh', () => {
    const { unmount } = renderWithProviders(<App />, ['/scan/message'])
    expect(
      screen.getByRole('heading', { level: 1, name: /Paste the message you received\./i })
    ).toBeTruthy()
    expect(screen.getByRole('link', { name: 'Message' }).getAttribute('aria-current')).toBe('page')
    unmount()

    const shotMount = renderWithProviders(<App />, ['/scan/screenshot'])
    expect(
      screen.getByRole('heading', { level: 1, name: /Upload a screenshot of the message\./i })
    ).toBeTruthy()
    expect(screen.getByRole('link', { name: 'Screenshot' }).getAttribute('aria-current')).toBe('page')
    shotMount.unmount()

    renderWithProviders(<App />, ['/scan/url'])
    expect(
      screen.getByRole('heading', { level: 1, name: /Check a link without opening it\./i })
    ).toBeTruthy()
    expect(screen.getByRole('link', { name: 'Link' }).getAttribute('aria-current')).toBe('page')
  })
})

describe('Language switching and persistence', () => {
  it('switches between English, Hindi, and Gujarati, updates document attributes, and persists in localStorage', () => {
    const { unmount } = renderWithProviders(<LanguageToggle />)

    const hiBtn = screen.getByRole('button', { name: 'हिन्दी' })
    fireEvent.click(hiBtn)
    expect(document.documentElement.lang).toBe('hi')
    expect(document.body.dataset.lang).toBe('hi')
    expect(localStorage.getItem(LANG_STORAGE_KEY)).toBe('hi')

    unmount()
    renderWithProviders(<LanguageToggle />)
    expect(document.documentElement.lang).toBe('hi')
    expect(screen.getByRole('button', { name: 'हिन्दी' }).getAttribute('aria-pressed')).toBe('true')

    const guBtn = screen.getByRole('button', { name: 'ગુજરાતી' })
    fireEvent.click(guBtn)
    expect(document.documentElement.lang).toBe('gu')
    expect(localStorage.getItem(LANG_STORAGE_KEY)).toBe('gu')
  })
})

describe('AnnotatedMessage keyboard accessibility', () => {
  it('renders highlighted phrases as interactive buttons and displays the explanation on activation', () => {
    renderWithProviders(
      <AnnotatedMessage
        text="Your SBI account will be blocked today. Share OTP."
        highlightedPhrases={[
          {
            phrase: 'will be blocked today',
            severity: 'high',
            reason: 'Creates panic to rush you.',
          },
        ]}
      />
    )

    const phraseBtn = screen.getByRole('button', { name: 'will be blocked today' })
    expect(phraseBtn.getAttribute('aria-pressed')).toBe('false')

    fireEvent.click(phraseBtn)
    expect(phraseBtn.getAttribute('aria-pressed')).toBe('true')
    expect(screen.getByText('Creates panic to rush you.')).toBeTruthy()
  })
})

describe('ScanResultView safety', () => {
  it('renders nothing when result is null', () => {
    const { container } = renderWithProviders(<ScanResultView result={null} />)
    expect(container.firstChild).toBeNull()
  })

  it('displays score, band label, and indicative-assessment disclaimer for valid results', () => {
    renderWithProviders(
      <ScanResultView
        result={{
          success: true,
          riskScore: 87,
          riskLevel: 'high',
          category: 'Fake KYC',
          summary: 'High risk banking scam.',
          submittedText: 'Your account will be blocked today.',
          highlightedPhrases: ['will be blocked today'],
          detectedIndicators: ['Urgency threat'],
          safetyRecommendations: ['Preserve the message as evidence.'],
        }}
      />
    )

    expect(screen.getByText('High risk')).toBeTruthy()
    expect(screen.getByText('87')).toBeTruthy()
    expect(screen.getByText(/indicative assessment/i)).toBeTruthy()
  })

  it('resets selected highlight state when ScanResultView receives a new scan result', () => {
    const firstResult = {
      success: true,
      scanType: 'message',
      riskScore: 85,
      riskLevel: 'high',
      submittedText: 'Share OTP immediately.',
      highlightedPhrases: [{ phrase: 'Share OTP', severity: 'high', reason: 'First reason.' }],
      detectedIndicators: [],
      safetyRecommendations: [],
    }
    const secondResult = {
      success: true,
      scanType: 'screenshot',
      riskScore: 45,
      riskLevel: 'medium',
      submittedText: 'Enter UPI PIN to claim cashback.',
      highlightedPhrases: [{ phrase: 'Enter UPI PIN', severity: 'medium', reason: 'Second reason.' }],
      detectedIndicators: [],
      safetyRecommendations: [],
    }

    const { rerender } = renderWithProviders(<ScanResultView result={firstResult} />)
    fireEvent.click(screen.getByRole('button', { name: 'Share OTP' }))
    expect(screen.getByText('First reason.')).toBeTruthy()

    rerender(
      <MemoryRouter>
        <LanguageProvider>
          <ScanResultView result={secondResult} />
        </LanguageProvider>
      </MemoryRouter>
    )
    expect(screen.queryByText('First reason.')).toBeNull()
    expect(screen.getByRole('button', { name: 'Enter UPI PIN' }).getAttribute('aria-pressed')).toBe('false')
  })
})

describe('UrlResultView safety', () => {
  it('never renders a submitted suspicious URL as a clickable <a> link and never calls unverified URLs safe', () => {
    renderWithProviders(
      <UrlResultView
        result={{
          success: true,
          submittedUrl: 'http://sbi-kyc-update.in/verify',
          normalizedUrl: 'http://sbi-kyc-update.in/verify',
          verificationStatus: 'unable_to_verify',
          urlIndicators: [],
          threatProviders: [],
          safetyRecommendations: [],
        }}
      />
    )

    expect(screen.getByText('Unable to verify')).toBeTruthy()
    expect(screen.getByText(/Do not treat it as safe/i)).toBeTruthy()
    const suspiciousLink = screen.queryByRole('link', { name: /sbi-kyc-update/i })
    expect(suspiciousLink).toBeNull()
  })
})

describe('EmergencyHelpPage official resources', () => {
  it('displays helpline 1930 and cybercrime.gov.in portal link', () => {
    renderWithProviders(<EmergencyHelpPage />)
    expect(screen.getByText('1930')).toBeTruthy()
    const portalLink = screen.getByRole('link', { name: /Open reporting portal/i })
    expect(portalLink.getAttribute('href')).toBe('https://cybercrime.gov.in/')
  })
})

describe('Unknown route redirect', () => {
  it('redirects unknown routes safely back to LandingPage and closes mobile menu on navigation', () => {
    renderWithProviders(<App />, ['/non-existent-route'])
    expect(screen.getByText(/Feels wrong\? Check it before you tap\./i)).toBeTruthy()

    const toggleBtn = screen.getByRole('button', { name: 'Open navigation menu' })
    fireEvent.click(toggleBtn)
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('true')

    fireEvent.click(screen.getByRole('link', { name: 'Scanner Dashboard' }))
    expect(toggleBtn.getAttribute('aria-expanded')).toBe('false')
    expect(screen.getByText(/What would you like to check\?/i)).toBeTruthy()
  })
})