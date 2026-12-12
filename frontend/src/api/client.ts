import axios from 'axios'

const TOKEN_KEY = 'ticketing.token'

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

/** Same origin in development (Vite proxies /api); set VITE_API_URL when deployed. */
export const api = axios.create({ baseURL: `${import.meta.env.VITE_API_URL ?? ''}/api` })

let handleUnauthorized: () => void = () => {}

/** Register what happens when the session is no longer valid. */
export function onUnauthorized(handler: () => void) {
  handleUnauthorized = handler
}

api.interceptors.request.use((config) => {
  const token = tokenStore.get()
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(undefined, (error) => {
  // Only a request that carried a token can have an expired session.
  if (error.response?.status === 401 && error.config?.headers?.Authorization) handleUnauthorized()
  return Promise.reject(error)
})

export function apiErrorMessage(error: unknown): string {
  const { isAxiosError, response } = (error ?? {}) as {
    isAxiosError?: boolean
    response?: { status: number; data?: { detail?: unknown } }
  }
  if (typeof response?.data?.detail === 'string') return response.data.detail
  // No answer, or a gateway/server failure without our error body.
  if (isAxiosError && (!response || response.status >= 500)) {
    return 'Cannot reach the server. Check your connection and try again.'
  }
  return 'Something went wrong. Please try again.'
}
