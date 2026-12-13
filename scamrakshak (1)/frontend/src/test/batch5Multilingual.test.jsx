import { describe, expect, it } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { LanguageProvider } from '../context/LanguageContext'
import { UI_TEXT } from '../data/translations'
import { getScamsData } from '../data/scamsData'
import { ApiError } from '../api/client'
import LanguageToggle from '../components/LanguageToggle'
import ScanErrorBox from '../components/ScanErrorBox'
import ScanResultView from '../components/ScanResultView'

function collectShapeIssues(base, target, path = '') {
  const issues = []
  if (Array.isArray(base)) {
    if (!Array.isArray(target) || target.length !== base.length) {
      issues.push(`${path}: array length mismatch`)
      return issues
    }
    base.forEach((item, idx) => {
      issues.push(...collectShapeIssues(item, target[idx], `${path}[${idx}]`))
    })
    return issues
  }
  if (base && typeof base === 'object') {
    if (!target || typeof target !== 'object') {
      issues.push(`${path}: missing object`)
      return issues
    }
    Object.keys(base).forEach((key) => {
      const nextPath = path ? `${path}.${key}` : key
      if (!(key in target)) {
        issues.push(`${nextPath}: missing key`)
      } else {
        issues.push(...collectShapeIssues(base[key], target[key], nextPath))
      }
    })
    return issues
  }
  if (typeof base === 'string' && (typeof target !== 'string' || !target.trim())) {
    issues.push(`${path}: empty or non-string translation`)
  }
  return issues
}

describe('Batch 5: Complete EN / HI / GU translation parity', () => {
  it('has zero missing or empty keys in Hindi and Gujarati UI_TEXT dictionaries', () => {
    expect(collectShapeIssues(UI_TEXT.en, UI_TEXT.hi, 'hi')).toEqual([])
    expect(collectShapeIssues(UI_TEXT.en, UI_TEXT.gu, 'gu')).toEqual([])
  })

  it('provides all 7 Indian scam guides cleanly in English, Hindi, and Gujarati', () => {
    const enScams = getScamsData('en')
    const hiScams = getScamsData('hi')
    const guScams = getScamsData('gu')

    expect(enScams).toHaveLength(7)
    expect(hiScams).toHaveLength(7)
    expect(guScams).toHaveLength(7)

    expect(hiScams.map((s) => s.slug)).toEqual(enScams.map((s) => s.slug))
    expect(guScams.map((s) => s.slug)).toEqual(enScams.map((s) => s.slug))
  })
})

describe('Batch 5: Localized error messages and result severity tags', () => {
  it('displays network error and severity badges in Hindi and Gujarati when switched', () => {
    const err = new ApiError('English fallback network error', { code: 'NETWORK_ERROR' })

    render(
      <MemoryRouter>
        <LanguageProvider>
          <LanguageToggle />
          <ScanErrorBox error={err} />
          <ScanResultView
            result={{
              success: true,
              riskScore: 85,
              riskLevel: 'high',
              language: 'hi',
              submittedText: 'ओटीपी बताएं।',
              highlightedPhrases: ['ओटीपी बताएं'],
              detectedIndicators: [{ title: 'ओटीपी मांग', severity: 'high' }],
              safetyRecommendations: [],
            }}
          />
        </LanguageProvider>
      </MemoryRouter>
    )

    fireEvent.click(screen.getByRole('button', { name: 'हिन्दी' }))
    expect(screen.getByText(/ScamRakshak विश्लेषण सेवा से संपर्क नहीं हो पा रहा है/i)).toBeTruthy()
    expect(screen.getByText('उच्च')).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: 'ગુજરાતી' }))
    expect(screen.getByText(/ScamRakshak વિશ્લેષણ સેવાનો સંપર્ક થઈ શક્યો નથી/i)).toBeTruthy()
    expect(screen.getByText('ઊંચું')).toBeTruthy()
  })
})