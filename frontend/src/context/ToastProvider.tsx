import { type ReactNode, useEffect, useState } from 'react'
import { ToastContext } from './toast-context'

const VISIBLE_MS = 4000

export function ToastProvider({ children }: { children: ReactNode }) {
  const [message, setMessage] = useState<string | null>(null)

  useEffect(() => {
    if (!message) return
    const timer = setTimeout(() => setMessage(null), VISIBLE_MS)
    return () => clearTimeout(timer)
  }, [message])

  return (
    <ToastContext value={setMessage}>
      {children}
      {message && (
        <div role="status" className="fixed inset-x-4 bottom-4 z-50 mx-auto w-fit max-w-full rounded-xl bg-slate-900 px-5 py-3 text-sm font-medium text-white shadow-lg">
          ✓ {message}
        </div>
      )}
    </ToastContext>
  )
}
