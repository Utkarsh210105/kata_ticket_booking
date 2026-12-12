import { useState } from 'react'
import { deleteEvent, listEvents } from '../api/events'
import { AddSeatsModal } from '../components/AddSeatsModal'
import { ConfirmDialog } from '../components/ConfirmDialog'
import { EventFormModal } from '../components/EventFormModal'
import { EmptyState, ErrorAlert, PageHeader, Spinner } from '../components/feedback'
import { Pagination } from '../components/Pagination'
import { SeatsBadge } from '../components/SeatsBadge'
import { useToast } from '../context/toast-context'
import { useLoad } from '../hooks/useLoad'
import type { EventItem } from '../types'
import { formatDateTime, formatPrice } from '../utils/format'

const PAGE_SIZE = 20

type Dialog =
  | { kind: 'create' }
  | { kind: 'edit' | 'seats' | 'delete'; event: EventItem }
  | null

export function AdminPage() {
  const [offset, setOffset] = useState(0)
  const [dialog, setDialog] = useState<Dialog>(null)
  const { data, error, reload } = useLoad(async () => {
    const result = await listEvents({ limit: PAGE_SIZE, offset })
    // Deleting the last event on a page steps back instead of showing an empty one.
    if (result.items.length === 0 && offset > 0) setOffset(Math.max(0, offset - PAGE_SIZE))
    return result
  }, String(offset))
  const toast = useToast()
  const close = () => setDialog(null)

  async function remove(event: EventItem) {
    await deleteEvent(event.id)
    toast(`${event.name} deleted.`)
    reload()
  }

  return (
    <>
      <PageHeader
        title="Admin dashboard"
        subtitle="Manage upcoming events."
        action={<button type="button" className="btn-primary" onClick={() => setDialog({ kind: 'create' })}>+ Add event</button>}
      />
      <ErrorAlert message={error} />
      {!data && !error && <Spinner label="Loading events" />}
      {data?.items.length === 0 && <EmptyState title="No upcoming events">Add the first one.</EmptyState>}
      {data && data.items.length > 0 && (
        <div className="card overflow-hidden">
          {/* Below md each row is stacked, so the actions never need sideways scrolling. */}
          <table className="w-full text-left text-sm max-md:block">
            <thead className="bg-slate-100 text-xs text-slate-500 uppercase max-md:sr-only">
              <tr>
                {['Event', 'When', 'Price', 'Seats', 'Actions'].map((title) => (
                  <th key={title} scope="col" className="px-4 py-3">{title}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 max-md:block">
              {data.items.map((event) => (
                <tr key={event.id} className="max-md:flex max-md:flex-wrap max-md:items-center max-md:py-3">
                  <td className="px-4 py-3 max-md:w-full max-md:py-1">
                    <p className="font-semibold">{event.name}</p>
                    <p className="text-xs text-slate-500">{event.event_code} · {event.venue}</p>
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap max-md:py-1">{formatDateTime(event.starts_at)}</td>
                  <td className="px-4 py-3 max-md:py-1">{formatPrice(event.ticket_price)}</td>
                  <td className="px-4 py-3 max-md:py-1"><SeatsBadge seats={event.seats_available} /></td>
                  <td className="px-4 py-3 max-md:w-full max-md:pt-2">
                    <div className="flex flex-wrap gap-2">
                      <button type="button" className="btn-secondary" aria-label={`Edit ${event.name}`} onClick={() => setDialog({ kind: 'edit', event })}>Edit</button>
                      <button type="button" className="btn-secondary whitespace-nowrap" aria-label={`Add seats to ${event.name}`} onClick={() => setDialog({ kind: 'seats', event })}>+ Seats</button>
                      <button type="button" className="btn-danger" aria-label={`Delete ${event.name}`} onClick={() => setDialog({ kind: 'delete', event })}>Delete</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {data && <Pagination offset={offset} limit={PAGE_SIZE} total={data.total} onChange={setOffset} />}

      {dialog?.kind === 'create' && <EventFormModal onClose={close} onSaved={reload} />}
      {dialog?.kind === 'edit' && <EventFormModal event={dialog.event} onClose={close} onSaved={reload} />}
      {dialog?.kind === 'seats' && <AddSeatsModal event={dialog.event} onClose={close} onSaved={reload} />}
      {dialog?.kind === 'delete' && (
        <ConfirmDialog
          title="Delete this event?"
          message={`${dialog.event.name} and its cancelled bookings will be permanently removed.`}
          confirmLabel="Yes, delete"
          onConfirm={() => remove(dialog.event)}
          onClose={close}
        />
      )}
    </>
  )
}
