import { useCallback, useContext, useEffect, useState } from 'react'
import { checkBackendHealth } from '../api/healthApi'
import { BackendHealthContext } from '../context/backendHealthStore'

export function useBackendHealth() {
  const ctx = useContext(BackendHealthContext)
  const [localState, setLocalState] = useState({
    connectivity: 'checking',
    modelStatus: null,
    services: {},
  })

  useEffect(() => {
    if (ctx) return
    let active = true
    checkBackendHealth()
      .then((res) => {
        if (!active) return
        setLocalState({
          connectivity: 'online',
          modelStatus: res.modelStatus || null,
          services: res.services || {},
        })
      })
      .catch(() => {
        if (!active) return
        setLocalState({
          connectivity: 'offline',
          modelStatus: null,
          services: {},
        })
      })
    return () => {
      active = false
    }
  }, [ctx])

  const localRetry = useCallback(async () => {
    setLocalState((prev) => ({ ...prev, connectivity: 'checking' }))
    try {
      const res = await checkBackendHealth()
      setLocalState({
        connectivity: 'online',
        modelStatus: res.modelStatus || null,
        services: res.services || {},
      })
    } catch {
      setLocalState({
        connectivity: 'offline',
        modelStatus: null,
        services: {},
      })
    }
  }, [])

  if (ctx) return ctx
  return { ...localState, retry: localRetry }
}