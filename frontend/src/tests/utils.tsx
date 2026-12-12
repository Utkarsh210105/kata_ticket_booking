import { render } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { vi } from 'vitest'
import App from '../App'
import { fetchMe } from '../api/auth'
import type { Booking, EventItem, User } from '../types'

export const customer: User = { id: 2, name: 'Casey', email: 'casey@example.com', role: 'customer' }
export const admin: User = { id: 1, name: 'Ada', email: 'ada@example.com', role: 'admin' }

/** Render the whole app at a path, optionally as a logged-in user. */
export function renderApp(path: string, user?: User) {
  if (user) {
    localStorage.setItem('ticketing.token', 'test-token')
    vi.mocked(fetchMe).mockResolvedValue(user)
  }
  const actions = userEvent.setup()
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  )
  return actions
}

/** The shape axios rejects with when the API returns an error. */
export function apiError(status: number, detail: string, code = 'ERROR') {
  return { isAxiosError: true, response: { status, data: { detail, code } } }
}

const inDays = (days: number) => new Date(Date.now() + days * 86_400_000).toISOString()

export function makeEvent(overrides: Partial<EventItem> = {}): EventItem {
  return {
    id: 10,
    event_code: 'ROCK-001',
    name: 'Rock Night',
    venue: 'City Arena',
    category: 'concert',
    starts_at: inDays(7),
    ticket_price: '50.00',
    seats_available: 20,
    ...overrides,
  }
}

export function makeBooking(overrides: Partial<Booking> = {}): Booking {
  return {
    id: 100,
    tickets: 2,
    total_price: '100.00',
    status: 'confirmed',
    booked_at: inDays(-1),
    cancelled_at: null,
    can_cancel: true,
    event: makeEvent(),
    ...overrides,
  }
}

export const page = (items: EventItem[], total = items.length) => ({
  items,
  total,
  limit: 12,
  offset: 0,
})
