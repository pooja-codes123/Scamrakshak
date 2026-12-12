import { apiRequest, ApiError } from './client'
import { normalizeScanResult } from './messageApi'

/**
 * Uploads a screenshot image for OCR extraction and scam analysis.
 * Endpoint: POST /api/v1/scan/image (multipart/form-data)
 * Multipart field names:
 *  - file: uploaded PNG/JPG/WebP image file
 *  - language: 'auto' | 'en' | 'hi' | 'gu'
 */
export async function scanScreenshot({ file, language = 'auto' }) {
  if (!file) {
    throw new ApiError('No image file was provided for scanning.', {
      code: 'VALIDATION_ERROR',
    })
  }

  const formData = new FormData()
  formData.append('file', file)
  if (language) {
    formData.append('language', language)
  }

  const data = await apiRequest('/api/v1/scan/image', {
    method: 'POST',
    body: formData,
    isFormData: true,
    timeoutMs: 40000,
  })

  return normalizeScanResult(data, '', 'screenshot')
}