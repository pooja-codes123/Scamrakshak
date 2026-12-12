import { describe, expect, it } from 'vitest'
import {
  MAX_IMAGE_BYTES,
  MAX_MESSAGE_LENGTH,
  validateImageFile,
  validateMessageInput,
  validateUrlInput,
} from '../utils/validators'

describe('Message input validation', () => {
  it('rejects empty or whitespace-only messages', () => {
    const res = validateMessageInput('   ')
    expect(res.valid).toBe(false)
    expect(res.errorCode).toBe('MSG_EMPTY')
  })

  it('rejects messages shorter than 5 characters', () => {
    const res = validateMessageInput('hi')
    expect(res.valid).toBe(false)
    expect(res.errorCode).toBe('MSG_TOO_SHORT')
  })

  it('rejects messages exceeding the maximum length', () => {
    const longText = 'a'.repeat(MAX_MESSAGE_LENGTH + 1)
    const res = validateMessageInput(longText)
    expect(res.valid).toBe(false)
    expect(res.errorCode).toBe('MSG_TOO_LONG')
  })

  it('accepts valid messages in English, Hindi, or Gujarati', () => {
    expect(validateMessageInput('Share your OTP now').valid).toBe(true)
    expect(validateMessageInput('अपना ओटीपी साझा करें', 'hi').valid).toBe(true)
    expect(validateMessageInput('તમારો ઓટીપી શેર કરો', 'gu').valid).toBe(true)
  })
})

describe('URL validation', () => {
  it('rejects empty URLs', () => {
    const res = validateUrlInput('')
    expect(res.valid).toBe(false)
    expect(res.errorCode).toBe('URL_EMPTY')
  })

  it('blocks unsafe javascript:, data:, and non-http schemes plus whitespace', () => {
    expect(validateUrlInput('javascript:alert(1)').errorCode).toBe('URL_UNSAFE_SCHEME')
    expect(validateUrlInput('data:text/html,hello').errorCode).toBe('URL_UNSAFE_SCHEME')
    expect(validateUrlInput('ftp://example.com/file.zip').errorCode).toBe('URL_UNSAFE_SCHEME')
    expect(validateUrlInput('https://example.com/bad space').errorCode).toBe('URL_INVALID')
  })

  it('rejects incomplete hosts without a domain or IP', () => {
    expect(validateUrlInput('localhost-test').errorCode).toBe('URL_INVALID')
  })

  it('normalizes valid URLs safely without opening them', () => {
    const res = validateUrlInput('sbi-kyc-update.in/verify')
    expect(res.valid).toBe(true)
    expect(res.normalized).toBe('http://sbi-kyc-update.in/verify')

    const ipRes = validateUrlInput('http://185.23.77.10/login')
    expect(ipRes.valid).toBe(true)
  })
})

describe('Screenshot file validation', () => {
  it('rejects missing files', () => {
    expect(validateImageFile(null).errorCode).toBe('IMG_MISSING')
  })

  it('rejects non-image file types like PDF or SVG', () => {
    const pdfFile = new File(['dummy'], 'doc.pdf', { type: 'application/pdf' })
    expect(validateImageFile(pdfFile).errorCode).toBe('IMG_TYPE')
  })

  it('rejects images larger than 10 MB', () => {
    const bigFile = { name: 'big.png', type: 'image/png', size: MAX_IMAGE_BYTES + 1024 }
    expect(validateImageFile(bigFile).errorCode).toBe('IMG_SIZE')
  })

  it('accepts valid PNG/JPG/WebP screenshots within limit', () => {
    const pngFile = new File(['img'], 'screen.png', { type: 'image/png' })
    expect(validateImageFile(pngFile).valid).toBe(true)
  })
})