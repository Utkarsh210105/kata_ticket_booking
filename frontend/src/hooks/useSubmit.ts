import { useState } from 'react'
import { apiErrorMessage } from '../api/client'

/**
 * Busy and error state for a one-shot form action.
 *
 * `busy` stays true after success, because the caller then closes or leaves the form;
 * on failure it is released and `error` explains why.
 */
export function useSubmit() {
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  async function run(action: () => Promise<void>) {
    setBusy(true)
    try {
      await action()
    } catch (caught) {
      setError(apiErrorMessage(caught))
      setBusy(false)
    }
  }

  return { busy, error, setError, run }
}
