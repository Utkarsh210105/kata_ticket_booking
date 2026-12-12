import { type FormEvent, useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { apiErrorMessage } from '../api/client'
import { AuthCard } from '../components/AuthCard'
import { Field } from '../components/Field'
import { useAuth } from '../context/auth-context'

export function LoginPage() {
  const { user, login } = useAuth()
  const from = (useLocation().state as { from?: string } | null)?.from ?? '/events'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to={from} replace />

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (!email || !password) return setError('Enter your email and password.')
    setBusy(true)
    setError(null)
    try {
      await login({ email, password })
    } catch (caught) {
      setError(apiErrorMessage(caught))
      setBusy(false)
    }
  }

  return (
    <AuthCard
      title="Welcome back"
      submitLabel="Log in"
      busy={busy}
      error={error}
      onSubmit={submit}
      footer={
        <>
          New here?{' '}
          <Link to="/register" className="font-semibold text-violet-700">
            Create an account
          </Link>
        </>
      }
    >
      <Field label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <Field label="Password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} />
    </AuthCard>
  )
}
