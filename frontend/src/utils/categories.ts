import type { Category } from '../types'

export const CATEGORY_STYLES: Record<Category, { label: string; icon: string; gradient: string }> = {
  concert: { label: 'Concerts', icon: '🎵', gradient: 'from-violet-600 to-fuchsia-600' },
  conference: { label: 'Conferences', icon: '💡', gradient: 'from-sky-600 to-indigo-600' },
  sports: { label: 'Sports', icon: '🏆', gradient: 'from-emerald-600 to-teal-700' },
  theatre: { label: 'Theatre', icon: '🎭', gradient: 'from-rose-600 to-orange-600' },
  other: { label: 'More', icon: '✨', gradient: 'from-slate-700 to-slate-900' },
}
