import type { EventItem } from '../types'
import { hasStarted } from '../utils/format'

interface Props {
  event: EventItem
  onBook: (event: EventItem) => void
  className?: string
}

/** Disabled, with the reason as its label, when the event is sold out or has started. */
export function BookButton({ event, onBook, className = '' }: Props) {
  const started = hasStarted(event.starts_at)
  const soldOut = event.seats_available === 0
  const label = started ? 'Started' : soldOut ? 'Sold out' : 'Book'

  return (
    <button type="button" className={`btn-primary ${className}`} disabled={started || soldOut} onClick={() => onBook(event)}>
      {label}
      <span className="sr-only"> {event.name}</span>
    </button>
  )
}
