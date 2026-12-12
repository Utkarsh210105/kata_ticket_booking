import { type FormEvent, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { AuthCard } from '../components/AuthCard'
import { Field } from '../components/Field'
import { useAuth } from '../context/auth-context'
import { useSubmit } from '../hooks/useSubmit'

const MIN_PASSWORD = 8

export function RegisterPage() {
  const { user, register } = useAuth()
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const { busy, error, setError, run } = useSubmit()

  if (user) return <Navigate to="/events" replace />

  const update = (field: keyof typeof form) => (e: { target: { value: string } }) =>
    setForm((current) => ({ ...current, [field]: e.target.value }))

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (!form.name.trim() || !form.email.trim()) return setError('Enter your name and email.')
    if (form.password.length < MIN_PASSWORD) {
      return setError(`Password must be at least ${MIN_PASSWORD} characters.`)
    }
    setError(null)
    await run(async () => {
      await register(form)
    })
  }

  return (
    <AuthCard
      title="Create your account"
      submitLabel="Create account"
      busy={busy}
      error={error}
      onSubmit={submit}
      footer={
        <>
          Already registered?{' '}
          <Link to="/login" className="font-semibold text-violet-700">
            Log in
          </Link>
        </>
      }
    >
      <Field label="Name" autoComplete="name" value={form.name} onChange={update('name')} />
      <Field label="Email" type="email" autoComplete="email" value={form.email} onChange={update('email')} />
      <Field label="Password" type="password" autoComplete="new-password" value={form.password} onChange={update('password')} />
    </AuthCard>
  )
}
