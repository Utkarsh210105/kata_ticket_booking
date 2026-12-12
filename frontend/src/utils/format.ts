/** Single place to change the currency shown across the app. */
const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })
const dateTime = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export const formatPrice = (amount: string | number) => money.format(Number(amount))

export const formatDateTime = (iso: string) => dateTime.format(new Date(iso))

export const hasStarted = (startsAt: string) => new Date(startsAt).getTime() <= Date.now()

/** An ISO instant as the local "yyyy-mm-ddThh:mm" that datetime-local inputs expect. */
export function toLocalInput(iso: string): string {
  const date = new Date(iso)
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60_000)
  return local.toISOString().slice(0, 16)
}
