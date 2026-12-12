import { screen, waitFor, within } from '@testing-library/react'
import { bookTickets, cancelBooking, listMyBookings } from '../api/bookings'
import { fetchMe } from '../api/auth'
import { apiErrorMessage } from '../api/client'
import { deleteEvent, getEvent, listEvents } from '../api/events'
import { admin, apiError, customer, makeBooking, makeEvent, page, renderApp } from './utils'

vi.mock('../api/auth')
vi.mock('../api/events')
vi.mock('../api/bookings')

/** What axios rejects with when nothing answers. */
const networkError = { isAxiosError: true, message: 'Network Error' }

beforeEach(() => {
  vi.mocked(listEvents).mockResolvedValue(page([makeEvent()]))
})

describe('when the server cannot be reached', () => {
  it('says so instead of a generic message', () => {
    expect(apiErrorMessage(networkError)).toMatch(/cannot reach the server/i)
    expect(apiErrorMessage({ isAxiosError: true, response: { status: 502, data: '' } })).toMatch(
      /cannot reach the server/i,
    )
  })

  it('keeps the session and lets the user retry', async () => {
    localStorage.setItem('ticketing.token', 'test-token')
    vi.mocked(fetchMe).mockRejectedValueOnce(networkError).mockResolvedValue(customer)
    const user = renderApp('/events')

    const retry = await screen.findByRole('button', { name: /try again/i })
    expect(localStorage.getItem('ticketing.token')).toBe('test-token')
    await user.click(retry)

    expect(await screen.findByRole('heading', { name: /discover events/i })).toBeInTheDocument()
  })

  it('still logs out when the stored session is rejected', async () => {
    localStorage.setItem('ticketing.token', 'old-token')
    vi.mocked(fetchMe).mockRejectedValue(apiError(401, 'Please log in to continue.'))

    renderApp('/events')

    expect(await screen.findByRole('heading', { name: /welcome back/i })).toBeInTheDocument()
    expect(localStorage.getItem('ticketing.token')).toBeNull()
  })
})

describe('when data changes underneath the user', () => {
  async function failToBook(seatsAfter: number) {
    vi.mocked(listEvents)
      .mockResolvedValueOnce(page([makeEvent({ seats_available: 5 })]))
      .mockResolvedValue(page([makeEvent({ seats_available: seatsAfter })]))
    vi.mocked(bookTickets).mockRejectedValue(apiError(409, 'Not enough seats.'))
    const user = renderApp('/events', customer)
    await user.click(await screen.findByRole('button', { name: /^book\s*rock night/i }))
    await user.click(screen.getByRole('button', { name: /confirm booking/i }))
    return within(screen.getByRole('dialog'))
  }

  it('updates the seat limit in the open booking dialog', async () => {
    const dialog = await failToBook(1)

    expect(await dialog.findByText(/from 1 to 1\./i)).toBeInTheDocument()
  })

  it('says the event is sold out if the last seats went', async () => {
    const dialog = await failToBook(0)

    expect(await dialog.findByText(/now sold out/i)).toBeInTheDocument()
    expect(dialog.getByRole('button', { name: /confirm booking/i })).toBeDisabled()
  })

  it('refreshes My Bookings when a cancellation is refused', async () => {
    const booking = makeBooking()
    vi.mocked(listMyBookings)
      .mockResolvedValueOnce([booking])
      .mockResolvedValue([{ ...booking, can_cancel: false }])
    vi.mocked(cancelBooking).mockRejectedValue(apiError(409, 'This event has already started.'))
    const user = renderApp('/bookings', customer)

    await user.click(await screen.findByRole('button', { name: /cancel booking/i }))
    await user.click(screen.getByRole('button', { name: /yes, cancel/i }))

    await waitFor(() =>
      expect(screen.queryByRole('button', { name: /cancel booking/i })).not.toBeInTheDocument(),
    )
  })

  it('returns to the previous page when the last event on a page is deleted', async () => {
    let deleted = false
    vi.mocked(deleteEvent).mockImplementation(async () => {
      deleted = true
    })
    vi.mocked(listEvents).mockImplementation(async ({ offset }) => {
      if (offset === 0) return page([makeEvent({ id: 1, name: 'First Page Show' })], deleted ? 20 : 21)
      return deleted ? page([], 20) : page([makeEvent({ id: 2, name: 'Lonely Show' })], 21)
    })
    const user = renderApp('/admin', admin)

    await user.click(await screen.findByRole('button', { name: /next/i }))
    await user.click(await screen.findByRole('button', { name: /delete lonely show/i }))
    await user.click(screen.getByRole('button', { name: /yes, delete/i }))

    expect(await screen.findByRole('cell', { name: /first page show/i })).toBeInTheDocument()
  })

  it('sends an expired session back to the login page', async () => {
    const { api, tokenStore } = await import('../api/client')
    renderApp('/events', customer)
    await screen.findByRole('heading', { name: /discover events/i })

    tokenStore.set('expired')
    await api
      .get('/events', {
        adapter: (config) =>
          Promise.reject(Object.assign(new Error('401'), { config, response: { status: 401 } })),
      })
      .catch(() => {})

    expect(await screen.findByRole('heading', { name: /welcome back/i })).toBeInTheDocument()
  })
})

describe('bad links', () => {
  it('shows "not found" for a non-numeric event id without calling the API', async () => {
    renderApp('/events/abc', customer)

    expect(await screen.findByRole('alert')).toHaveTextContent(/event not found/i)
    expect(getEvent).not.toHaveBeenCalled()
  })
})
