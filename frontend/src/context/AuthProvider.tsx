import { type ReactNode, useCallback, useEffect, useMemo, useState } from 'react'
import * as authApi from '../api/auth'
import { onUnauthorized, tokenStore } from '../api/client'
import type { User } from '../types'
import { AuthContext, type AuthState } from './auth-context'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(() => tokenStore.get() !== null)

  const logout = useCallback(() => {
    tokenStore.clear()
    setUser(null)
  }, [])

  useEffect(() => {
    onUnauthorized(logout)
    if (!tokenStore.get()) return
    authApi
      .fetchMe()
      .then(setUser)
      .catch(logout)
      .finally(() => setLoading(false))
  }, [logout])

  const login = useCallback(async (credentials: authApi.Credentials) => {
    const session = await authApi.login(credentials)
    tokenStore.set(session.access_token)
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
    () => ({ user, loading, login, register, logout }),
    [user, loading, login, register, logout],
  )

  return <AuthContext value={value}>{children}</AuthContext>
}
