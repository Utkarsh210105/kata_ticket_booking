import { screen, waitFor, within } from '@testing-library/react'
import { addSeats, createEvent, deleteEvent, listEvents, updateEvent } from '../api/events'
import { admin, apiError, makeEvent, page, renderApp } from './utils'

vi.mock('../api/auth')
vi.mock('../api/events')
vi.mock('../api/bookings')

const event = makeEvent()

beforeEach(() => {
  vi.mocked(listEvents).mockResolvedValue(page([event]))
})

async function openAdmin() {
  const user = renderApp('/admin', admin)
  await screen.findByRole('cell', { name: /rock night/i })
  return user
}

const dialog = () => within(screen.getByRole('dialog'))

async function fillEventForm(user: ReturnType<typeof renderApp>) {
  const form = dialog()
  await user.type(form.getByLabelText(/event code/i), 'TALK-9')
  await user.type(form.getByLabelText(/^name/i), 'Big Talk')
  await user.type(form.getByLabelText(/venue/i), 'Main Hall')
  await user.selectOptions(form.getByLabelText(/category/i), 'conference')
  await user.type(form.getByLabelText(/date and time/i), '2031-05-04T18:30')
  await user.type(form.getByLabelText(/ticket price/i), '250')
  await user.type(form.getByLabelText(/seats/i), '100')
}

const newEvent = {
  event_code: 'TALK-9',
  name: 'Big Talk',
  venue: 'Main Hall',
  category: 'conference',
  starts_at: new Date(2031, 4, 4, 18, 30).toISOString(),
  ticket_price: '250',
  seats_available: 100,
}

describe('admin dashboard', () => {
  it('adds an event', async () => {
    vi.mocked(createEvent).mockResolvedValue(event)
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /add event/i }))
    await fillEventForm(user)
    await user.click(dialog().getByRole('button', { name: /create event/i }))

    expect(createEvent).toHaveBeenCalledWith(newEvent)
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(listEvents).toHaveBeenCalledTimes(2)
  })

  it('shows the duplicate code error and keeps the form open', async () => {
    vi.mocked(createEvent).mockRejectedValue(apiError(409, 'An event with code TALK-9 already exists.'))
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /add event/i }))
    await fillEventForm(user)
    await user.click(dialog().getByRole('button', { name: /create event/i }))

    expect(await dialog().findByRole('alert')).toHaveTextContent('TALK-9 already exists')
  })

  it('asks for every field before submitting', async () => {
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /add event/i }))
    await user.click(dialog().getByRole('button', { name: /create event/i }))

    expect(dialog().getByRole('alert')).toHaveTextContent(/fill in every field/i)
    expect(createEvent).not.toHaveBeenCalled()
  })

  it('updates details without touching the seat count', async () => {
    vi.mocked(updateEvent).mockResolvedValue(event)
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /edit rock night/i }))
    expect(dialog().queryByLabelText(/seats/i)).not.toBeInTheDocument()
    const name = dialog().getByLabelText(/^name/i)
    expect(name).toHaveValue('Rock Night')
    await user.clear(name)
    await user.type(name, 'Rock Night II')
    await user.click(dialog().getByRole('button', { name: /save changes/i }))

    const [id, body] = vi.mocked(updateEvent).mock.calls[0]
    expect(id).toBe(10)
    expect(body.name).toBe('Rock Night II')
    expect(body).not.toHaveProperty('seats_available')
  })

  it('adds seats', async () => {
    vi.mocked(addSeats).mockResolvedValue(event)
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /add seats to rock night/i }))
    await user.type(dialog().getByLabelText(/seats to add/i), '50')
    await user.click(dialog().getByRole('button', { name: /^add seats$/i }))

    expect(addSeats).toHaveBeenCalledWith(10, 50)
    expect(await screen.findByRole('status')).toHaveTextContent(/50 seats added/i)
  })

  it('deletes an event after confirmation', async () => {
    vi.mocked(deleteEvent).mockResolvedValue()
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /delete rock night/i }))
    expect(deleteEvent).not.toHaveBeenCalled()
    await user.click(dialog().getByRole('button', { name: /yes, delete/i }))

    expect(deleteEvent).toHaveBeenCalledWith(10)
  })

  it('explains why an event cannot be deleted', async () => {
    vi.mocked(deleteEvent).mockRejectedValue(apiError(409, 'This event has confirmed bookings and cannot be deleted.'))
    const user = await openAdmin()

    await user.click(screen.getByRole('button', { name: /delete rock night/i }))
    await user.click(dialog().getByRole('button', { name: /yes, delete/i }))

    expect(await dialog().findByRole('alert')).toHaveTextContent('confirmed bookings')
  })
})
