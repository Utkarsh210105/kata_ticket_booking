import { screen, waitFor } from '@testing-library/react'
import { getEvent, listEvents, searchEvents } from '../api/events'
import { apiError, customer, makeEvent, page, renderApp } from './utils'

vi.mock('../api/auth')
vi.mock('../api/events')
vi.mock('../api/bookings')

beforeEach(() => {
  vi.mocked(listEvents).mockResolvedValue(page([makeEvent()]))
  vi.mocked(searchEvents).mockResolvedValue(page([makeEvent({ name: 'Matched Show' })]))
})

const bookButton = (label: string) =>
  screen.findByRole('button', { name: new RegExp(`^${label}\\s*rock night`, 'i') })

describe('event dashboard', () => {
  it('lists upcoming events with venue, price and seats left', async () => {
    renderApp('/events', customer)

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByText('City Arena')).toBeInTheDocument()
    expect(screen.getByText('₹50.00')).toBeInTheDocument()
    expect(screen.getByText(/20 seats left/i)).toBeInTheDocument()
  })

  it('shows an empty state', async () => {
    vi.mocked(listEvents).mockResolvedValue(page([]))

    renderApp('/events', customer)

    expect(await screen.findByText(/no events found/i)).toBeInTheDocument()
  })

  it('shows the error when loading fails', async () => {
    vi.mocked(listEvents).mockRejectedValue(apiError(500, 'Server is unavailable'))

    renderApp('/events', customer)

    expect(await screen.findByRole('alert')).toHaveTextContent('Server is unavailable')
  })

  it.each([
    ['is available', {}, 'Book', false],
    ['is sold out', { seats_available: 0 }, 'Sold out', true],
    ['has started', { starts_at: '2020-01-01T10:00:00Z' }, 'Started', true],
  ])('sets the book button correctly when the event %s', async (_case, overrides, label, disabled) => {
    vi.mocked(listEvents).mockResolvedValue(page([makeEvent(overrides)]))

    renderApp('/events', customer)

    const button = await bookButton(label)
    expect((button as HTMLButtonElement).disabled).toBe(disabled)
  })

  it('pages through results', async () => {
    vi.mocked(listEvents).mockResolvedValue(page([makeEvent()], 30))
    const user = renderApp('/events', customer)

    await user.click(await screen.findByRole('button', { name: /next/i }))

    await waitFor(() => expect(listEvents).toHaveBeenLastCalledWith({ limit: 12, offset: 12 }))
  })
})

describe('search and filters', () => {
  it('searches by name, venue, category, dates and price', async () => {
    const user = renderApp('/events', customer)

    await user.type(await screen.findByLabelText(/search by name/i), 'rock')
    await user.type(screen.getByLabelText(/venue/i), 'arena')
    await user.selectOptions(screen.getByLabelText(/category/i), 'concert')
    await user.type(screen.getByLabelText(/from date/i), '2031-01-05')
    await user.type(screen.getByLabelText(/to date/i), '2031-02-06')
    await user.type(screen.getByLabelText(/min price/i), '10')
    await user.type(screen.getByLabelText(/max price/i), '90')

    await waitFor(() =>
      expect(searchEvents).toHaveBeenLastCalledWith({
        q: 'rock',
        venue: 'arena',
        category: 'concert',
        // Whole days in the visitor's own timezone.
        date_from: new Date(2031, 0, 5, 0, 0, 0, 0).toISOString(),
        date_to: new Date(2031, 1, 6, 23, 59, 59, 999).toISOString(),
        min_price: '10',
        max_price: '90',
        limit: 12,
        offset: 0,
      }),
    )
    expect(await screen.findByRole('heading', { name: 'Matched Show' })).toBeInTheDocument()
  })

  it('applies the category from a landing page link', async () => {
    renderApp('/events?category=sports', customer)

    await waitFor(() =>
      expect(searchEvents).toHaveBeenCalledWith({ category: 'sports', limit: 12, offset: 0 }),
    )
  })

  it('returns to all events when filters are cleared', async () => {
    const user = renderApp('/events?category=sports', customer)
    await screen.findByRole('heading', { name: 'Matched Show' })

    await user.click(screen.getByRole('button', { name: /clear filters/i }))

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
  })
})

describe('event details', () => {
  it('shows one event', async () => {
    vi.mocked(getEvent).mockResolvedValue(makeEvent())

    renderApp('/events/10', customer)

    expect(await screen.findByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByText('ROCK-001')).toBeInTheDocument()
    expect(getEvent).toHaveBeenCalledWith(10)
    expect(await bookButton('Book')).toBeEnabled()
  })

  it('explains when the event does not exist', async () => {
    vi.mocked(getEvent).mockRejectedValue(apiError(404, 'Event not found.'))

    renderApp('/events/999', customer)

    expect(await screen.findByRole('alert')).toHaveTextContent('Event not found.')
  })
})

describe('filters on small screens', () => {
  it('can be expanded and collapsed', async () => {
    const user = renderApp('/events', customer)
    const toggle = await screen.findByRole('button', { name: /more filters/i })
    expect(toggle).toHaveAttribute('aria-expanded', 'false')

    await user.click(toggle)

    expect(screen.getByRole('button', { name: /fewer filters/i })).toHaveAttribute('aria-expanded', 'true')
  })
})
