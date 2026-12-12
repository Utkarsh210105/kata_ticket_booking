import { useState } from 'react'
import { Link } from 'react-router-dom'
import { cancelBooking, listMyBookings } from '../api/bookings'
import { ConfirmDialog } from '../components/ConfirmDialog'
import { EmptyState, ErrorAlert, PageHeader, Spinner } from '../components/feedback'
import { useToast } from '../context/toast-context'
import { useLoad } from '../hooks/useLoad'
import type { Booking } from '../types'
import { formatDateTime, formatPrice } from '../utils/format'

export function MyBookingsPage() {
  const { data: bookings, error, reload } = useLoad(listMyBookings, 'mine')
  const [toCancel, setToCancel] = useState<Booking | null>(null)
  const toast = useToast()

  async function cancel(booking: Booking) {
    try {
      await cancelBooking(booking.id)
      toast('Booking cancelled. Your seats have been released.')
    } finally {
      reload() // also after a refusal, so the list shows why it is no longer possible
    }
  }

  return (
    <>
      <PageHeader title="My Bookings" subtitle="Everything you have booked, newest first." />
      <ErrorAlert message={error} />
      {!bookings && !error && <Spinner label="Loading bookings" />}
      {bookings?.length === 0 && (
        <EmptyState title="No bookings yet">
          <Link to="/events" className="btn-primary mt-3">Find an event</Link>
        </EmptyState>
      )}
      <div className="space-y-4">
        {bookings?.map((booking) => (
          <BookingCard key={booking.id} booking={booking} onCancel={() => setToCancel(booking)} />
        ))}
      </div>
      {toCancel && (
        <ConfirmDialog
          title="Cancel this booking?"
          message={`Your ${toCancel.tickets} ticket(s) for ${toCancel.event.name} will be released.`}
          confirmLabel="Yes, cancel"
          onConfirm={() => cancel(toCancel)}
          onClose={() => setToCancel(null)}
        />
      )}
    </>
  )
}

function BookingCard({ booking, onCancel }: { booking: Booking; onCancel: () => void }) {
  const cancelled = booking.status === 'cancelled'

  return (
    <article className={`card flex flex-col gap-4 p-5 sm:flex-row sm:items-center ${cancelled ? 'opacity-70' : ''}`}>
      <div className="flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="text-lg font-bold">{booking.event.name}</h2>
          <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${cancelled ? 'bg-slate-200 text-slate-600' : 'bg-emerald-100 text-emerald-800'}`}>
            {booking.status}
          </span>
        </div>
        <p className="mt-1 text-sm text-slate-500">
          {formatDateTime(booking.event.starts_at)} · {booking.event.venue}
        </p>
        <p className="mt-1 text-xs text-slate-400">Booked {formatDateTime(booking.booked_at)}</p>
      </div>
      <div className="flex items-center justify-between gap-6 sm:justify-end">
        <div className="sm:text-right">
          <p className="text-sm text-slate-500">{booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'}</p>
          <p className="text-lg font-extrabold">{formatPrice(booking.total_price)}</p>
        </div>
        {booking.can_cancel && (
          <button type="button" className="btn-danger" onClick={onCancel}>Cancel booking</button>
        )}
      </div>
    </article>
  )
}
