import type { EventInput, EventItem, EventPage, SearchFilters } from '../types'
import { api } from './client'

export interface Paging {
  limit: number
  offset: number
}

export const listEvents = async (paging: Paging) =>
  (await api.get<EventPage>('/events', { params: paging })).data

export const searchEvents = async (filters: SearchFilters & Paging) =>
  (await api.get<EventPage>('/events/search', { params: filters })).data

export const getEvent = async (id: number) => (await api.get<EventItem>(`/events/${id}`)).data

export const createEvent = async (body: EventInput) =>
  (await api.post<EventItem>('/events', body)).data

export const updateEvent = async (id: number, body: EventInput) =>
  (await api.put<EventItem>(`/events/${id}`, body)).data

export const deleteEvent = async (id: number) => {
  await api.delete(`/events/${id}`)
}

export const addSeats = async (id: number, seats: number) =>
  (await api.post<EventItem>(`/events/${id}/add-seats`, { seats })).data
