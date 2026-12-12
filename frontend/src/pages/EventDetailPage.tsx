import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getEvent } from '../api/events'
import { BookButton } from '../components/BookButton'
import { BookingModal } from '../components/BookingModal'
import { ErrorAlert, Spinner } from '../components/feedback'
import { SeatsBadge } from '../components/SeatsBadge'
import { useLoad } from '../hooks/useLoad'
import { CATEGORY_STYLES } from '../utils/categories'
import { formatDateTime, formatPrice } from '../utils/format'

export function EventDetailPage() {
  const id = Number(useParams().id)
  const [booking, setBooking] = useState(false)
  const { data: event, error, reload } = useLoad(
    () =>
      Number.isInteger(id) && id > 0
        ? getEvent(id)
        : Promise.reject({ response: { status: 404, data: { detail: 'Event not found.' } } }),
    String(id),
  )

  return (
    <>
      <Link to="/events" className="mb-4 inline-block text-sm font-semibold text-violet-700">
        ← All events
      </Link>
      <ErrorAlert message={error} />
      {!event && !error && <Spinner label="Loading event" />}
      {event && (
        <article className="card overflow-hidden">
          <div className={`bg-gradient-to-br ${CATEGORY_STYLES[event.category].gradient} px-6 py-12 text-white sm:px-10`}>
            <span aria-hidden className="text-5xl">{CATEGORY_STYLES[event.category].icon}</span>
            <h1 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-4xl">{event.name}</h1>
            <p className="mt-2 capitalize text-white/80">{event.category}</p>
          </div>
          <div className="grid gap-8 p-6 sm:p-10 md:grid-cols-[1fr_auto]">
            <dl className="grid gap-5 sm:grid-cols-2">
              <Detail term="When" value={formatDateTime(event.starts_at)} />
              <Detail term="Where" value={event.venue} />
              <Detail term="Event code" value={event.event_code} />
              <div>
                <dt className="text-sm text-slate-500">Availability</dt>
                <dd className="mt-1"><SeatsBadge seats={event.seats_available} /></dd>
              </div>
            </dl>
            <div className="flex flex-col gap-3 md:min-w-56 md:border-l md:border-slate-100 md:pl-8">
              <p className="text-sm text-slate-500">Price per ticket</p>
              <p className="text-3xl font-extrabold">{formatPrice(event.ticket_price)}</p>
              <BookButton event={event} onBook={() => setBooking(true)} />
            </div>
          </div>
        </article>
      )}
      {booking && event && <BookingModal event={event} onClose={() => setBooking(false)} onAttempt={reload} />}
    </>
  )
}

function Detail({ term, value }: { term: string; value: string }) {
  return (
    <div>
      <dt className="text-sm text-slate-500">{term}</dt>
      <dd className="mt-1 font-semibold">{value}</dd>
    </div>
  )
}
