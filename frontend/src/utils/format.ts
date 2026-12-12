/** Single place to change the currency shown across the app. */
const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })
const dateTime = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export const formatPrice = (amount: string | number) => money.format(Number(amount))

export const formatDateTime = (iso: string) => dateTime.format(new Date(iso))

export const hasStarted = (startsAt: string) => new Date(startsAt).getTime() <= Date.now()
