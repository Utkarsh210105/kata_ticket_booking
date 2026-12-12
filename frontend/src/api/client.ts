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
  const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail
  return typeof detail === 'string' ? detail : 'Something went wrong. Please try again.'
}
