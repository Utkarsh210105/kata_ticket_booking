import type { Booking } from '../types'
import { api } from './client'

export const bookTickets = async (eventId: number, tickets: number) =>
  (await api.post<Booking>(`/events/${eventId}/book`, { tickets })).data

export const listMyBookings = async () => (await api.get<Booking[]>('/bookings/me')).data

export const cancelBooking = async (id: number) =>
  (await api.post<Booking>(`/bookings/${id}/cancel`)).data
