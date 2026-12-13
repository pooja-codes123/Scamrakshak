import { describe, expect, it } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { LanguageProvider } from '../context/LanguageContext'
import MessageScannerPage from '../pages/MessageScannerPage'
import UrlScannerPage from '../pages/UrlScannerPage'
import EmergencyHelpPage from '../pages/EmergencyHelpPage'
import ScanResultView from '../components/ScanResultView'

function renderWithProviders(ui) {
  return render(
    <MemoryRouter>
      <LanguageProvider>{ui}</LanguageProvider>
    </MemoryRouter>
  )
}

describe('Batch 4: Accessibility, empty-submit validation & focus management', () => {
  it('shows accessible validation alert and returns focus on empty Message Scanner submit', () => {
    renderWithProviders(<MessageScannerPage />)

    const submitBtn = screen.getByRole('button', { name: 'Analyze message' })
    fireEvent.click(submitBtn)

    const alert = screen.getByRole('alert')
    expect(alert.textContent).toMatch(/Please paste or type a message/i)

    const textarea = screen.getByLabelText('Paste the message you received.')
    expect(textarea.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(textarea)
  })

  it('shows accessible validation alert and returns focus on empty URL Scanner submit', () => {
    renderWithProviders(<UrlScannerPage />)

    fireEvent.click(screen.getByRole('button', { name: 'Check link' }))

    const alert = screen.getByRole('alert')
    expect(alert.textContent).toMatch(/Please paste a website link/i)

    const input = screen.getByLabelText('Website link to check')
    expect(input.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(input)
  })

  it('announces scan result summary via screen-reader status live region', () => {
    renderWithProviders(
      <ScanResultView
        result={{
          success: true,
          riskScore: 52,
          riskLevel: 'medium',
          summary: 'Suspicious job offer detected.',
          submittedText: 'Earn Rs 5,000 daily.',
          highlightedPhrases: [],
          detectedIndicators: [],
          safetyRecommendations: [],
        }}
      />
    )

    const status = screen.getByRole('status')
    expect(status.textContent).toContain('Medium risk: 52 / 100')
    expect(status.textContent).toContain('Suspicious job offer detected.')
  })

  it('renders EmergencyHelpPage breadcrumb and Larger text toggle state', () => {
    renderWithProviders(<EmergencyHelpPage />)

    expect(screen.getByRole('link', { name: 'Scanner Dashboard' }).getAttribute('href')).toBe('/dashboard')
    const toggle = screen.getByRole('button', { name: 'Larger text' })
    expect(toggle.getAttribute('aria-pressed')).toBe('false')
    fireEvent.click(toggle)
    expect(toggle.getAttribute('aria-pressed')).toBe('true')
  })
})