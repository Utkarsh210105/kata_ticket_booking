import { Link, NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../context/auth-context'

const navClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive ? 'bg-violet-100 text-violet-800' : 'text-slate-600 hover:bg-slate-100'
  }`

export function Layout() {
  const { user, logout } = useAuth()

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/90 backdrop-blur">
        <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3">
          <Link to="/" className="mr-auto flex items-center gap-2 text-lg font-extrabold tracking-tight">
            <span aria-hidden className="grid size-8 place-items-center rounded-lg bg-violet-600 text-white">
              🎟
            </span>
            Stubly
          </Link>
          {user ? (
            <>
              <div className="order-last flex w-full gap-1 sm:order-none sm:w-auto">
                <NavLink to="/events" className={navClass}>
                  Events
                </NavLink>
                <NavLink to="/bookings" className={navClass}>
                  My Bookings
                </NavLink>
                {user.role === 'admin' && (
                  <NavLink to="/admin" className={navClass}>
                    Admin
                  </NavLink>
                )}
              </div>
              <span className="hidden text-sm text-slate-500 md:inline">{user.name}</span>
              <button type="button" className="btn-secondary" onClick={logout}>
                Log out
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login" className={navClass}>
                Log in
              </NavLink>
              <Link to="/register" className="btn-primary">
                Sign up
              </Link>
            </>
          )}
        </nav>
      </header>
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">
        <Outlet />
      </main>
      <footer className="border-t border-slate-200 py-6 text-center text-sm text-slate-500">
        Stubly · Event ticket booking
      </footer>
    </div>
  )
}
