import { type ReactNode, useCallback, useEffect, useMemo, useState } from 'react'
import * as authApi from '../api/auth'
import { apiErrorMessage, onUnauthorized, tokenStore } from '../api/client'
import type { User } from '../types'
import { AuthContext, type AuthState } from './auth-context'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(() => tokenStore.get() !== null)

  const [sessionError, setSessionError] = useState<string | null>(null)

  const logout = useCallback(() => {
    tokenStore.clear()
    setSessionError(null)
    setUser(null)
  }, [])

  const restoreSession = useCallback(() => {
    authApi
      .fetchMe()
      .then(setUser)
      .catch((error) => {
        // Only a rejected token ends the session; an outage must not log people out.
        if (error.response?.status === 401) logout()
        else setSessionError(apiErrorMessage(error))
      })
      .finally(() => setLoading(false))
  }, [logout])

  useEffect(() => {
    onUnauthorized(logout)
    if (tokenStore.get()) restoreSession()
  }, [logout, restoreSession])

  const retrySession = useCallback(() => {
    setSessionError(null)
    setLoading(true)
    restoreSession()
  }, [restoreSession])

  const login = useCallback(async (credentials: authApi.Credentials) => {
    const session = await authApi.login(credentials)
    tokenStore.set(session.access_token)
    setSessionError(null)
    setUser(session.user)
  }, [])

  const register = useCallback(
    async (registration: authApi.Registration) => {
      await authApi.register(registration)
      await login({ email: registration.email, password: registration.password })
    },
    [login],
  )

  const value = useMemo<AuthState>(
    () => ({ user, loading, sessionError, retrySession, login, register, logout }),
    [user, loading, sessionError, retrySession, login, register, logout],
  )

  return <AuthContext value={value}>{children}</AuthContext>
}
