import { useCallback, useEffect, useRef, useState } from 'react'
import { apiErrorMessage } from '../api/client'

/**
 * Load data whenever `key` changes. Late responses from an older key are ignored, and
 * the previous data stays on screen while the next request is in flight.
 */
export function useLoad<T>(load: () => Promise<T>, key: string) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [version, setVersion] = useState(0)
  const loader = useRef(load)

  useEffect(() => {
    loader.current = load
  })

  useEffect(() => {
    let stale = false
    loader
      .current()
      .then((result) => {
        if (stale) return
        setData(result)
        setError(null)
      })
      .catch((caught) => {
        if (stale) return
        setData(null)
        setError(apiErrorMessage(caught))
      })
    return () => {
      stale = true
    }
  }, [key, version])

  const reload = useCallback(() => setVersion((current) => current + 1), [])

  return { data, error, reload }
}
