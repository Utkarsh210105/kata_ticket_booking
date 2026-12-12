import { type FormEvent, useState } from 'react'
import { apiErrorMessage } from '../api/client'
import { addSeats } from '../api/events'
import { useToast } from '../context/toast-context'
import type { EventItem } from '../types'
import { ErrorAlert } from './feedback'
import { Field } from './Field'
import { Modal } from './Modal'

interface Props {
  event: EventItem
  onClose: () => void
  onSaved: () => void
}

export function AddSeatsModal({ event, onClose, onSaved }: Props) {
  const toast = useToast()
  const [amount, setAmount] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const seats = Number(amount)
  const valid = Number.isInteger(seats) && seats >= 1

  async function submit(e: FormEvent) {
    e.preventDefault()
    if (!valid) return
    setBusy(true)
    try {
      await addSeats(event.id, seats)
      toast(`${seats} seats added to ${event.name}.`)
      onSaved()
      onClose()
    } catch (caught) {
      setError(apiErrorMessage(caught))
      setBusy(false)
    }
  }

  return (
    <Modal title={`Add seats to ${event.name}`} onClose={onClose}>
      <form onSubmit={submit} noValidate className="space-y-4">
        <p className="text-sm text-slate-500">Currently {event.seats_available} available.</p>
        <Field label="Seats to add" type="number" min="1" step="1" value={amount} onChange={(e) => setAmount(e.target.value)} />
        <ErrorAlert message={error} />
        <button type="submit" className="btn-primary w-full" disabled={!valid || busy}>Add seats</button>
      </form>
    </Modal>
  )
}
