const RAW_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
export const API_BASE_URL = RAW_BASE_URL.replace(/\/+$/, '')

export class ApiError extends Error {
  constructor(message, { code = 'UNKNOWN_ERROR', status = null, details = null } = {}) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
    this.details = details
  }
}

/**
 * Sends an HTTP request to the FastAPI backend with timeout, JSON validation,
 * and strict rejection of unsuccessful responses (`success: false`).
 */
export async function apiRequest(endpoint, options = {}) {
  const {
    method = 'GET',
    body = null,
    isFormData = false,
    timeoutMs = 20000,
  } = options

  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)

  const headers = {}
  if (!isFormData && body !== null) {
    headers['Content-Type'] = 'application/json'
  }

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method,
      headers,
      body: isFormData ? body : body !== null ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    })

    let data = null
    const contentType = response.headers.get('content-type') || ''
    if (contentType.includes('application/json')) {
      try {
        data = await response.json()
      } catch {
        throw new ApiError('The server returned unreadable JSON data.', {
          code: 'INVALID_RESPONSE',
          status: response.status,
        })
      }
    }

    if (!response.ok) {
      const serverMessage =
        (typeof data?.detail === 'string' && data.detail) ||
        (typeof data?.message === 'string' && data.message) ||
        (typeof data?.error === 'string' && data.error) ||
        `The analysis service returned an error (HTTP ${response.status}).`

      throw new ApiError(serverMessage, {
        code:
          response.status >= 400 && response.status < 500
            ? 'VALIDATION_ERROR'
            : 'SERVER_ERROR',
        status: response.status,
        details: data,
      })
    }

    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      throw new ApiError('The server returned an unexpected response format.', {
        code: 'INVALID_RESPONSE',
        status: response.status,
      })
    }

    if (data.success === false) {
      const failureReason =
        (typeof data.error === 'string' && data.error) ||
        (typeof data.detail === 'string' && data.detail) ||
        (typeof data.message === 'string' && data.message) ||
        'The analysis service reported that the scan could not be completed.'

      throw new ApiError(failureReason, {
        code: 'ANALYSIS_FAILED',
        status: response.status,
        details: data,
      })
    }

    return data
  } catch (err) {
    if (err instanceof ApiError) {
      throw err
    }
    if (err.name === 'AbortError') {
      throw new ApiError('The analysis request timed out. Please try again.', {
        code: 'TIMEOUT_ERROR',
      })
    }
    throw new ApiError(
      'Unable to reach the ScamRakshak analysis service. Make sure the backend server is running and try again.',
      { code: 'NETWORK_ERROR' }
    )
  } finally {
    clearTimeout(timer)
  }
}