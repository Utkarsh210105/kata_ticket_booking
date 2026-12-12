import { createContext, useContext } from 'react'
import type { Credentials, Registration } from '../api/auth'
import type { User } from '../types'

export interface AuthState {
  user: User | null
  /** True while a stored session is being checked. */
  loading: boolean
  /** Set when the stored session could not be checked (server unreachable). */
  sessionError: string | null
  retrySession: () => void
  login: (credentials: Credentials) => Promise<void>
  register: (registration: Registration) => Promise<void>
  logout: () => void
}

export const AuthContext = createContext<AuthState | null>(null)

export function useAuth(): AuthState {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth must be used inside <AuthProvider>')
  return value
}
