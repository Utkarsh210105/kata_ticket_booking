import type { AxiosRequestConfig } from 'axios'
import { api, apiErrorMessage, onUnauthorized, tokenStore } from '../api/client'
import { apiError } from './utils'

const respond = (status: number) => (config: AxiosRequestConfig) => {
  const response = { data: {}, status, statusText: '', headers: {}, config: config as never }
  return status < 400
    ? Promise.resolve(response)
    : Promise.reject(Object.assign(new Error('failed'), { isAxiosError: true, response, config }))
}

describe('api client', () => {
  it('sends the stored token as a bearer header', async () => {
    tokenStore.set('abc')

    const response = await api.get('/x', { adapter: respond(200) })

    expect(response.config.headers.Authorization).toBe('Bearer abc')
  })

  it('reports an expired session when an authenticated request gets 401', async () => {
    const handler = vi.fn()
    onUnauthorized(handler)
    tokenStore.set('abc')

    await expect(api.get('/x', { adapter: respond(401) })).rejects.toThrow()

    expect(handler).toHaveBeenCalledOnce()
  })

  it('does not treat a failed login as an expired session', async () => {
    const handler = vi.fn()
    onUnauthorized(handler)

    await expect(api.post('/auth/login', {}, { adapter: respond(401) })).rejects.toThrow()

    expect(handler).not.toHaveBeenCalled()
  })

  it('prefers the API error message and falls back to a readable one', () => {
    expect(apiErrorMessage(apiError(409, 'Sold out'))).toBe('Sold out')
    expect(apiErrorMessage(new Error('boom'))).toMatch(/something went wrong/i)
  })
})
