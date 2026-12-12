import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/auth-context'
import type { Role } from '../types'
import { ErrorAlert, Spinner } from './feedback'

/** Gate for routes that need a session (and optionally a role). The API enforces this too. */
export function ProtectedRoute({ role }: { role?: Role }) {
  const { user, loading, sessionError, retrySession } = useAuth()
  const location = useLocation()

  if (loading) return <Spinner label="Checking your session" />
  if (sessionError) {
    return (
      <div className="mx-auto max-w-md space-y-4 text-center">
        <ErrorAlert message={sessionError} />
        <button type="button" className="btn-primary" onClick={retrySession}>
          Try again
        </button>
      </div>
    )
  }
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  if (role && user.role !== role) return <Navigate to="/events" replace />
  return <Outlet />
}
