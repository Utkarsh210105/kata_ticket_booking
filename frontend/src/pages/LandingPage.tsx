import { Link } from 'react-router-dom'
import { useAuth } from '../context/auth-context'
import { CATEGORY_STYLES } from '../utils/categories'
import { CATEGORIES } from '../types'

const PROMISES = [
  { title: 'Live seat counts', text: 'What you see is what is left. No overselling, ever.' },
  { title: 'Price locked in', text: 'Your total is fixed the moment you book.' },
  { title: 'Easy cancellation', text: 'Change of plans? Cancel any time before the show starts.' },
]

export function LandingPage() {
  const { user } = useAuth()

  return (
    <div className="space-y-12">
      <section className="overflow-hidden rounded-3xl bg-gradient-to-br from-slate-950 via-violet-950 to-fuchsia-900 px-6 py-16 text-white sm:px-14 sm:py-24">
        <p className="text-sm font-semibold tracking-widest text-fuchsia-300 uppercase">Concerts · Talks · Matches · Theatre</p>
        <h1 className="mt-4 max-w-2xl text-4xl font-extrabold tracking-tight sm:text-6xl">
          Your next great night starts here.
        </h1>
        <p className="mt-5 max-w-xl text-lg text-violet-100">
          Find events worth leaving home for and book your seats in seconds.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link to={user ? '/events' : '/register'} className="btn bg-white text-slate-900 hover:bg-violet-100">
            {user ? 'Browse events' : 'Get started'}
          </Link>
          {!user && (
            <Link to="/login" className="btn border border-white/30 text-white hover:bg-white/10">
              I have an account
            </Link>
          )}
        </div>
      </section>

      <section aria-label="Categories" className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        {CATEGORIES.map((category) => (
          <Link
            key={category}
            to={user ? `/events?category=${category}` : '/register'}
            className={`rounded-2xl bg-gradient-to-br ${CATEGORY_STYLES[category].gradient} p-5 text-white transition hover:-translate-y-1 hover:shadow-lg`}
          >
            <span aria-hidden className="text-3xl">{CATEGORY_STYLES[category].icon}</span>
            <span className="mt-3 block font-semibold">{CATEGORY_STYLES[category].label}</span>
          </Link>
        ))}
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        {PROMISES.map(({ title, text }) => (
          <div key={title} className="card p-6">
            <h2 className="font-semibold">{title}</h2>
            <p className="mt-2 text-sm text-slate-500">{text}</p>
          </div>
        ))}
      </section>
    </div>
  )
}
