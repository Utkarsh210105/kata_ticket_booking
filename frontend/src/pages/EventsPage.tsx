import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { listEvents, searchEvents } from '../api/events'
import { BookingModal } from '../components/BookingModal'
import { EventCard } from '../components/EventCard'
import { EmptyState, ErrorAlert, PageHeader, Spinner } from '../components/feedback'
import { Pagination } from '../components/Pagination'
import { SearchFilters } from '../components/SearchFilters'
import { useDebounced } from '../hooks/useDebounced'
import { useLoad } from '../hooks/useLoad'
import type { EventItem, SearchFilters as Filters } from '../types'
import { toApiFilters } from '../utils/filters'

const PAGE_SIZE = 12

export function EventsPage() {
  const [searchParams] = useSearchParams()
  const [filters, setFilters] = useState<Filters>(() => {
    const category = searchParams.get('category')
    return category ? { category } : {}
  })
  const [offset, setOffset] = useState(0)
  const [selected, setSelected] = useState<EventItem | null>(null)

  const query = useDebounced(JSON.stringify(toApiFilters(filters)))
  const { data, error, loading, reload } = useLoad(
    () => {
      const applied: Filters = JSON.parse(query)
      const paging = { limit: PAGE_SIZE, offset }
      return Object.keys(applied).length > 0
        ? searchEvents({ ...applied, ...paging })
        : listEvents(paging)
    },
    `${query}:${offset}`,
  )

  function changeFilters(next: Filters) {
    setFilters(next)
    setOffset(0)
  }

  return (
    <>
      <PageHeader
        title="Discover events"
        subtitle={data ? `${data.total} upcoming ${data.total === 1 ? 'event' : 'events'}` : undefined}
      />
      <SearchFilters values={filters} onChange={changeFilters} />
      <ErrorAlert message={error} />
      {loading && !data && <Spinner label="Loading events" />}
      {data && data.items.length === 0 && (
        <EmptyState title="No events found">Try a different search or clear the filters.</EmptyState>
      )}
      {data && data.items.length > 0 && (
        <>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((event) => (
              <EventCard key={event.id} event={event} onBook={setSelected} />
            ))}
          </div>
          <Pagination offset={offset} limit={PAGE_SIZE} total={data.total} onChange={setOffset} />
        </>
      )}
      {selected && <BookingModal event={selected} onClose={() => setSelected(null)} onAttempt={reload} />}
    </>
  )
}
