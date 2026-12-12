import { screen } from '@testing-library/react'
import { login, register } from '../api/auth'
import { listMyBookings } from '../api/bookings'
import { listEvents, searchEvents } from '../api/events'
import { apiError, customer, page, renderApp } from './utils'

vi.mock('../api/auth')
vi.mock('../api/events')
vi.mock('../api/bookings')

beforeEach(() => {
  vi.mocked(listEvents).mockResolvedValue(page([]))
  vi.mocked(searchEvents).mockResolvedValue(page([]))
  vi.mocked(listMyBookings).mockResolvedValue([])
})

const heading = (name: RegExp) => screen.findByRole('heading', { name })

describe('protected routes', () => {
  it('sends anonymous visitors to the login page', async () => {
    renderApp('/events')

    expect(await heading(/welcome back/i)).toBeInTheDocument()
  })

  it('keeps customers out of the admin area', async () => {
    renderApp('/admin', customer)

    expect(await heading(/discover events/i)).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /admin/i })).not.toBeInTheDocument()
  })
})

describe('login', () => {
  it('logs in, stores the token and opens the events page', async () => {
    vi.mocked(login).mockResolvedValue({ access_token: 'jwt-123', user: customer })
    const user = renderApp('/login')

    await user.type(await screen.findByLabelText(/email/i), 'casey@example.com')
    await user.type(screen.getByLabelText(/password/i), 'password-1')
    await user.click(screen.getByRole('button', { name: /log in/i }))

    expect(await heading(/discover events/i)).toBeInTheDocument()
    expect(login).toHaveBeenCalledWith({ email: 'casey@example.com', password: 'password-1' })
    expect(localStorage.getItem('ticketing.token')).toBe('jwt-123')
  })

  it('shows the server message when the credentials are wrong', async () => {
    vi.mocked(login).mockRejectedValue(apiError(401, 'Incorrect email or password.'))
    const user = renderApp('/login')

    await user.type(await screen.findByLabelText(/email/i), 'casey@example.com')
    await user.type(screen.getByLabelText(/password/i), 'wrong-pass')
    await user.click(screen.getByRole('button', { name: /log in/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Incorrect email or password.')
    expect(localStorage.getItem('ticketing.token')).toBeNull()
  })

  it('logs out and forgets the token', async () => {
    const user = renderApp('/events', customer)

    await user.click(await screen.findByRole('button', { name: /log out/i }))

    expect(await heading(/welcome back/i)).toBeInTheDocument()
    expect(localStorage.getItem('ticketing.token')).toBeNull()
  })
})

describe('registration', () => {
  async function fill(user: ReturnType<typeof renderApp>, password: string) {
    await user.type(await screen.findByLabelText(/name/i), 'Casey')
    await user.type(screen.getByLabelText(/email/i), 'casey@example.com')
    await user.type(screen.getByLabelText(/password/i), password)
    await user.click(screen.getByRole('button', { name: /create account/i }))
  }

  it('rejects a short password without calling the API', async () => {
    const user = renderApp('/register')

    await fill(user, 'short')

    expect(await screen.findByRole('alert')).toHaveTextContent(/at least 8 characters/i)
    expect(register).not.toHaveBeenCalled()
  })

  it('creates the account and logs straight in', async () => {
    vi.mocked(register).mockResolvedValue(customer)
    vi.mocked(login).mockResolvedValue({ access_token: 'jwt-123', user: customer })
    const user = renderApp('/register')

    await fill(user, 'password-1')

    expect(await heading(/discover events/i)).toBeInTheDocument()
    expect(register).toHaveBeenCalledWith({
      name: 'Casey',
      email: 'casey@example.com',
      password: 'password-1',
    })
  })
})
