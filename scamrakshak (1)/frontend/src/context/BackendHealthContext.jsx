import { useCallback, useEffect, useState } from 'react'
import { checkBackendHealth } from '../api/healthApi'
import { BackendHealthContext } from './backendHealthStore'

const INITIAL_STATE = {
  connectivity: 'checking', // 'checking' | 'online' | 'offline'
  modelStatus: null,
  services: {},
}

export function BackendHealthProvider({ children }) {
  const [health, setHealth] = useState(INITIAL_STATE)

  useEffect(() => {
    let active = true
    checkBackendHealth()
      .then((res) => {
        if (!active) return
        setHealth({
          connectivity: 'online',
          modelStatus: res.modelStatus || null,
          services: res.services || {},
        })
      })
      .catch(() => {
        if (!active) return
        setHealth({
          connectivity: 'offline',
          modelStatus: null,
          services: {},
        })
      })
    return () => {
      active = false
    }
  }, [])

  const retry = useCallback(async () => {
    setHealth((prev) => ({ ...prev, connectivity: 'checking' }))
    try {
      const res = await checkBackendHealth()
      setHealth({
        connectivity: 'online',
        modelStatus: res.modelStatus || null,
        services: res.services || {},
      })
    } catch {
      setHealth({
        connectivity: 'offline',
        modelStatus: null,
        services: {},
      })
    }
  }, [])

  return (
    <BackendHealthContext.Provider value={{ ...health, retry }}>
      {children}
    </BackendHealthContext.Provider>
  )
}