import { apiRequest } from './client'

/**
 * Checks whether the FastAPI backend is reachable and inspects module readiness.
 * Endpoint: GET /api/v1/health
 */
export async function checkBackendHealth() {
  const data = await apiRequest('/api/v1/health', {
    method: 'GET',
    timeoutMs: 6000,
  })
  return {
    online: true,
    status: data?.status || 'healthy',
    modelStatus: data?.model_status || null,
    services: data?.services && typeof data.services === 'object' ? data.services : {},
    raw: data,
  }
}