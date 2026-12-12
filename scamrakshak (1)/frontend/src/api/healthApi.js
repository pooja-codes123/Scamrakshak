import { apiRequest } from './client'

/**
 * Checks whether the FastAPI backend is reachable.
 * Endpoint: GET /api/v1/health
 */
export async function checkBackendHealth() {
  const data = await apiRequest('/api/v1/health', {
    method: 'GET',
    timeoutMs: 6000,
  })
  return {
    online: true,
    status: data?.status || 'ok',
    modelStatus: data?.model_status || null,
    raw: data,
  }
}