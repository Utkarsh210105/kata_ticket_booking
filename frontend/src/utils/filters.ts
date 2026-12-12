import type { SearchFilters } from '../types'

/** Start or end of a yyyy-mm-dd day in the visitor's timezone, as an ISO instant. */
function dayBound(date: string, end: boolean): string {
  const [year, month, day] = date.split('-').map(Number)
  const bound = end
    ? new Date(year, month - 1, day, 23, 59, 59, 999)
    : new Date(year, month - 1, day)
  return bound.toISOString()
}

/** Turn form values into API parameters, leaving out anything blank. */
export function toApiFilters(form: SearchFilters): SearchFilters {
  const set = Object.entries(form).filter(([, value]) => value?.trim())
  const filters: SearchFilters = Object.fromEntries(set)
  if (filters.date_from) filters.date_from = dayBound(filters.date_from, false)
  if (filters.date_to) filters.date_to = dayBound(filters.date_to, true)
  return filters
}
