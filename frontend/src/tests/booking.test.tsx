import { screen, waitFor, within } from '@testing-library/react'
import { bookTickets, cancelBooking, listMyBookings } from '../api/bookings'
import { listEvents } from '../api/events'
import { apiError, customer, makeBooking, makeEvent, page, renderApp } from './utils'

vi.mock('../api/auth')
vi.mock('../api/events')
vi.mock('../api/bookings')

async function openBooking(overrides = {}) {
  vi.mocked(listEvents).mockResolvedValue(page([makeEvent(overrides)]))
  const user = renderApp('/events', customer)
  await user.click(await screen.findByRole('button', { name: /^book\s*rock night/i }))
  return { user, dialog: within(screen.getByRole('dialog')) }
}

describe('booking tickets', () => {
  it('books the chosen number of tickets and confirms', async () => {
    vi.mocked(bookTickets).mockResolvedValue(makeBooking({ tickets: 3, total_price: '150.00' }))
    const { user, dialog } = await openBooking()

    await user.click(dialog.getByRole('button', { name: /more tickets/i }))
    await user.click(dialog.getByRole('button', { name: /more tickets/i }))
    expect(dialog.getByText('₹150.00')).toBeInTheDocument()
    await user.click(dialog.getByRole('button', { name: /confirm booking/i }))

    expect(await dialog.findByRole('heading', { name: /booking confirmed/i })).toBeInTheDocument()
    expect(bookTickets).toHaveBeenCalledWith(10, 3)
    // Seat counts on the page are refreshed.
    await waitFor(() => expect(listEvents).toHaveBeenCalledTimes(2))
  })

  it.each(['0', '1.5', '21', ''])('does not allow a quantity of "%s"', async (quantity) => {
    const { user, dialog } = await openBooking({ seats_available: 20 })

    const input = dialog.getByLabelText(/number of tickets/i)
    await user.clear(input)
    if (quantity) await user.type(input, quantity)

    expect(dialog.getByRole('button', { name: /confirm booking/i })).toBeDisabled()
  })

  it('shows why a booking failed and keeps the dialog open', async () => {
    vi.mocked(bookTickets).mockRejectedValue(apiError(409, 'Not enough seats: only 0 left.'))
    const { user, dialog } = await openBooking()

    await user.click(dialog.getByRole('button', { name: /confirm booking/i }))

    expect(await dialog.findByRole('alert')).toHaveTextContent('only 0 left')
  })

  it('closes with the Escape key', async () => {
    const { user } = await openBooking()

    await user.keyboard('{Escape}')

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })
})

describe('my bookings', () => {
  const cancellable = makeBooking({ id: 1, event: makeEvent({ name: 'Upcoming Gig' }) })
  const finished = makeBooking({
    id: 2,
    can_cancel: false,
    event: makeEvent({ name: 'Old Gig', starts_at: '2020-01-01T10:00:00Z' }),
  })
  const cardFor = async (name: string) =>
    within((await screen.findByRole('heading', { name })).closest('article')!)

  it('lists bookings and offers cancel only when allowed', async () => {
    vi.mocked(listMyBookings).mockResolvedValue([cancellable, finished])

    renderApp('/bookings', customer)

    const upcoming = await cardFor('Upcoming Gig')
    expect(upcoming.getByText('₹100.00')).toBeInTheDocument()
    expect(upcoming.getByText('confirmed')).toBeInTheDocument()
    expect(upcoming.getByRole('button', { name: /cancel booking/i })).toBeInTheDocument()
    expect((await cardFor('Old Gig')).queryByRole('button', { name: /cancel/i })).not.toBeInTheDocument()
  })

  it('cancels after confirmation', async () => {
    const cancelled = { ...cancellable, status: 'cancelled' as const, can_cancel: false }
    vi.mocked(listMyBookings).mockResolvedValueOnce([cancellable]).mockResolvedValue([cancelled])
    vi.mocked(cancelBooking).mockResolvedValue(cancelled)
    const user = renderApp('/bookings', customer)

    await user.click(await screen.findByRole('button', { name: /cancel booking/i }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: /yes, cancel/i }))

    expect(cancelBooking).toHaveBeenCalledWith(1)
    expect((await cardFor('Upcoming Gig')).getByText('cancelled')).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent(/booking cancelled/i)
  })

  it('shows the reason when cancelling fails', async () => {
    vi.mocked(listMyBookings).mockResolvedValue([cancellable])
    vi.mocked(cancelBooking).mockRejectedValue(apiError(409, 'This event has already started.'))
    const user = renderApp('/bookings', customer)

    await user.click(await screen.findByRole('button', { name: /cancel booking/i }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: /yes, cancel/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('already started')
  })

  it('has an empty state', async () => {
    vi.mocked(listMyBookings).mockResolvedValue([])

    renderApp('/bookings', customer)

    expect(await screen.findByText(/no bookings yet/i)).toBeInTheDocument()
  })
})
