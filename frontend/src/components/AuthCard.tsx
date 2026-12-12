import type { FormEventHandler, ReactNode } from 'react'
import { ErrorAlert } from './feedback'

interface Props {
  title: string
  submitLabel: string
  busy: boolean
  error: string | null
  onSubmit: FormEventHandler<HTMLFormElement>
  children: ReactNode
  footer: ReactNode
}

/** Shared frame for the login and registration forms. */
export function AuthCard({ title, submitLabel, busy, error, onSubmit, children, footer }: Props) {
  return (
    <div className="mx-auto max-w-md py-6">
      <div className="card p-7 sm:p-9">
        <h1 className="mb-6 text-2xl font-bold tracking-tight">{title}</h1>
        <form onSubmit={onSubmit} noValidate className="space-y-4">
          {children}
          <ErrorAlert message={error} />
          <button type="submit" className="btn-primary w-full" disabled={busy}>
            {busy ? 'Please wait…' : submitLabel}
          </button>
        </form>
        <p className="mt-5 text-center text-sm text-slate-500">{footer}</p>
      </div>
    </div>
  )
}
