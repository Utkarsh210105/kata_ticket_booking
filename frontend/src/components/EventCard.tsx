import { Link } from 'react-router-dom'
import type { EventItem } from '../types'
import { CATEGORY_STYLES } from '../utils/categories'
import { formatDateTime, formatPrice } from '../utils/format'
import { BookButton } from './BookButton'
import { SeatsBadge } from './SeatsBadge'

export function EventCard({ event, onBook }: { event: EventItem; onBook: (event: EventItem) => void }) {
  const style = CATEGORY_STYLES[event.category]

  return (
    <article className="card group flex flex-col overflow-hidden transition hover:-translate-y-1 hover:shadow-xl">
      <div className={`flex items-start justify-between bg-gradient-to-br ${style.gradient} p-5 text-white`}>
        <span aria-hidden className="text-4xl">{style.icon}</span>
        <span className="rounded-full bg-white/20 px-3 py-1 text-xs font-semibold capitalize">{event.category}</span>
      </div>
      <div className="flex flex-1 flex-col gap-3 p-5">
        <p className="text-sm font-semibold text-violet-700">{formatDateTime(event.starts_at)}</p>
        <h2 className="text-lg leading-snug font-bold">
          <Link to={`/events/${event.id}`} className="hover:text-violet-700">
            {event.name}
          </Link>
        </h2>
        <p className="text-sm text-slate-500">{event.venue}</p>
        <SeatsBadge seats={event.seats_available} />
        <div className="mt-auto flex items-center justify-between border-t border-slate-100 pt-4">
          <p className="text-lg font-extrabold">{formatPrice(event.ticket_price)}</p>
          <BookButton event={event} onBook={onBook} />
        </div>
      </div>
    </article>
  )
}
