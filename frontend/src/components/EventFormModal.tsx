import { type FormEvent, useId, useState } from 'react'
import { apiErrorMessage } from '../api/client'
import { createEvent, updateEvent } from '../api/events'
import { useToast } from '../context/toast-context'
import { CATEGORIES, type Category, type EventInput, type EventItem } from '../types'
import { CATEGORY_STYLES } from '../utils/categories'
import { toLocalInput } from '../utils/format'
import { ErrorAlert } from './feedback'
import { Field } from './Field'
import { Modal } from './Modal'

interface Props {
  /** The event being edited; omit to create one. */
  event?: EventItem
  onClose: () => void
  onSaved: () => void
}

/** Add or edit an event. Seats are set on creation; afterwards use "Add seats". */
export function EventFormModal({ event, onClose, onSaved }: Props) {
  const categoryId = useId()
  const toast = useToast()
  const [form, setForm] = useState({
    event_code: event?.event_code ?? '',
    name: event?.name ?? '',
    venue: event?.venue ?? '',
    category: event?.category ?? 'concert',
    starts_at: event ? toLocalInput(event.starts_at) : '',
    ticket_price: event?.ticket_price ?? '',
    seats_available: '',
  })
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  const bind = (field: keyof typeof form) => ({
    value: form[field],
    onChange: (e: { target: { value: string } }) =>
      setForm((current) => ({ ...current, [field]: e.target.value })),
  })

  async function submit(e: FormEvent) {
    e.preventDefault()
    const required = Object.entries(form).filter(([field]) => !event || field !== 'seats_available')
    if (required.some(([, value]) => !value.trim())) return setError('Please fill in every field.')

    const { seats_available, starts_at, category, ...text } = form
    const body: EventInput = {
      ...text,
      category: category as Category,
      starts_at: new Date(starts_at).toISOString(),
      ...(event ? {} : { seats_available: Number(seats_available) }),
    }
    setBusy(true)
    setError(null)
    try {
      await (event ? updateEvent(event.id, body) : createEvent(body))
      toast(event ? 'Event updated.' : 'Event created.')
      onSaved()
      onClose()
    } catch (caught) {
      setError(apiErrorMessage(caught))
      setBusy(false)
    }
  }

  return (
    <Modal title={event ? 'Edit event' : 'Add event'} onClose={onClose}>
      <form onSubmit={submit} noValidate className="grid gap-4 sm:grid-cols-2">
        <Field label="Event code" {...bind('event_code')} />
        <Field label="Name" {...bind('name')} />
        <Field label="Venue" {...bind('venue')} />
        <div>
          <label htmlFor={categoryId} className="label">Category</label>
          <select id={categoryId} className="input" {...bind('category')}>
            {CATEGORIES.map((category) => (
              <option key={category} value={category}>{CATEGORY_STYLES[category].label}</option>
            ))}
          </select>
        </div>
        <Field label="Date and time" type="datetime-local" {...bind('starts_at')} />
        <Field label="Ticket price (₹)" type="number" min="0" step="0.01" {...bind('ticket_price')} />
        {!event && <Field label="Seats available" type="number" min="0" step="1" {...bind('seats_available')} />}
        <div className="space-y-3 sm:col-span-2">
          <ErrorAlert message={error} />
          <button type="submit" className="btn-primary w-full" disabled={busy}>
            {event ? 'Save changes' : 'Create event'}
          </button>
        </div>
      </form>
    </Modal>
  )
}
