import { type FormEvent, useId, useState } from 'react'
import { Link } from 'react-router-dom'
import { bookTickets } from '../api/bookings'
import { apiErrorMessage } from '../api/client'
import type { Booking, EventItem } from '../types'
import { formatDateTime, formatPrice } from '../utils/format'
import { ErrorAlert } from './feedback'
import { Modal } from './Modal'

interface Props {
  event: EventItem
  onClose: () => void
  /** Called after every attempt so the page can refresh seat counts. */
  onAttempt: () => void
}

export function BookingModal({ event, onClose, onAttempt }: Props) {
  const inputId = useId()
  const [quantity, setQuantity] = useState('1')
  const [booking, setBooking] = useState<Booking | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  const tickets = Number(quantity)
  const valid = Number.isInteger(tickets) && tickets >= 1 && tickets <= event.seats_available

  async function submit(e: FormEvent) {
    e.preventDefault()
    if (!valid) return
    setBusy(true)
    setError(null)
    try {
      setBooking(await bookTickets(event.id, tickets))
    } catch (caught) {
      setError(apiErrorMessage(caught))
    } finally {
      setBusy(false)
      onAttempt()
    }
  }

  if (booking) {
    return (
      <Modal title="Booking confirmed" onClose={onClose}>
        <p className="text-5xl" aria-hidden>🎉</p>
        <p className="mt-3 text-slate-600">
          {booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'} for <strong>{event.name}</strong>,{' '}
          {formatDateTime(event.starts_at)}. Total {formatPrice(booking.total_price)}.
        </p>
        <div className="mt-6 flex justify-end gap-3">
          <button type="button" className="btn-secondary" onClick={onClose}>Done</button>
          <Link to="/bookings" className="btn-primary">View my bookings</Link>
        </div>
      </Modal>
    )
  }

  const step = (by: number) =>
    setQuantity(String(Math.min(event.seats_available, Math.max(1, Math.floor(tickets || 0) + by))))

  return (
    <Modal title={`Book ${event.name}`} onClose={onClose}>
      <p className="text-sm text-slate-500">
        {formatDateTime(event.starts_at)} · {event.venue}
      </p>
      <form onSubmit={submit} noValidate className="mt-5 space-y-4">
        <div>
          <label htmlFor={inputId} className="label">Number of tickets</label>
          <div className="flex gap-2">
            <button type="button" className="btn-secondary w-12" aria-label="Fewer tickets" onClick={() => step(-1)}>−</button>
            <input id={inputId} type="number" min={1} max={event.seats_available} className="input text-center" value={quantity} onChange={(e) => setQuantity(e.target.value)} />
            <button type="button" className="btn-secondary w-12" aria-label="More tickets" onClick={() => step(1)}>+</button>
          </div>
          <p className={`mt-1.5 text-xs ${valid ? 'text-slate-500' : 'text-rose-700'}`}>
            {event.seats_available === 0
              ? 'This event is now sold out.'
              : `Choose a whole number from 1 to ${event.seats_available}.`}
          </p>
        </div>
        <div className="flex items-center justify-between rounded-xl bg-violet-50 px-4 py-3">
          <span className="text-sm text-slate-600">Total</span>
          <span className="text-xl font-extrabold">{valid ? formatPrice(tickets * Number(event.ticket_price)) : '—'}</span>
        </div>
        <ErrorAlert message={error} />
        <button type="submit" className="btn-primary w-full" disabled={!valid || busy}>
          {busy ? 'Booking…' : 'Confirm booking'}
        </button>
      </form>
    </Modal>
  )
}
