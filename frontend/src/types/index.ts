export type Role = 'admin' | 'customer'

export interface User {
  id: number
  name: string
  email: string
  role: Role
}

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre', 'other'] as const
export type Category = (typeof CATEGORIES)[number]

export interface EventItem {
  id: number
  event_code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  /** Decimal serialised as a string by the API. */
  ticket_price: string
  seats_available: number
}

export interface EventPage {
  items: EventItem[]
  total: number
  limit: number
  offset: number
}

export interface Booking {
  id: number
  tickets: number
  total_price: string
  status: 'confirmed' | 'cancelled'
  booked_at: string
  cancelled_at: string | null
  can_cancel: boolean
  event: EventItem
}

export interface EventInput {
  event_code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  ticket_price: string
  seats_available?: number
}

export interface SearchFilters {
  q?: string
  venue?: string
  category?: string
  date_from?: string
  date_to?: string
  min_price?: string
  max_price?: string
}
