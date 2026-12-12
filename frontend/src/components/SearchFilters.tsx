import { useId, useState } from 'react'
import { CATEGORIES, type SearchFilters as Filters } from '../types'
import { CATEGORY_STYLES } from '../utils/categories'
import { Field } from './Field'

interface Props {
  values: Filters
  onChange: (values: Filters) => void
}

export function SearchFilters({ values, onChange }: Props) {
  const categoryId = useId()
  const [expanded, setExpanded] = useState(false)
  // Below the sm breakpoint only the name search shows until the rest is expanded.
  const bind = (field: keyof Filters) => ({
    value: values[field] ?? '',
    onChange: (e: { target: { value: string } }) => onChange({ ...values, [field]: e.target.value }),
  })
  const active = Object.values(values).some(Boolean)

  return (
    <form role="search" onSubmit={(e) => e.preventDefault()} className="card mb-8 grid gap-4 p-5 sm:grid-cols-2 lg:grid-cols-4">
      <Field label="Search by name" type="search" placeholder="e.g. summit" {...bind('q')} />
      <button type="button" className="btn-secondary sm:hidden" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>
        {expanded ? 'Fewer filters' : 'More filters'}
      </button>
      {/* "contents" lets the children take part in the parent grid. */}
      <div className={`contents ${expanded ? '' : 'max-sm:[&>*]:hidden'}`}>
        <Field label="Venue" placeholder="e.g. Mumbai" {...bind('venue')} />
        <div>
          <label htmlFor={categoryId} className="label">Category</label>
          <select id={categoryId} className="input" {...bind('category')}>
            <option value="">All categories</option>
            {CATEGORIES.map((category) => (
              <option key={category} value={category}>
                {CATEGORY_STYLES[category].label}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-end">
          <button type="button" className="btn-secondary w-full" disabled={!active} onClick={() => onChange({})}>
            Clear filters
          </button>
        </div>
        <Field label="From date" type="date" {...bind('date_from')} />
        <Field label="To date" type="date" {...bind('date_to')} />
        <Field label="Min price" type="number" min="0" inputMode="decimal" {...bind('min_price')} />
        <Field label="Max price" type="number" min="0" inputMode="decimal" {...bind('max_price')} />
      </div>
    </form>
  )
}
