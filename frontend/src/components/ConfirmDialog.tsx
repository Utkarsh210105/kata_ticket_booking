import { useSubmit } from '../hooks/useSubmit'
import { ErrorAlert } from './feedback'
import { Modal } from './Modal'

interface Props {
  title: string
  message: string
  confirmLabel: string
  onConfirm: () => Promise<void>
  onClose: () => void
}

/** "Are you sure?" for destructive actions; stays open and explains if the action fails. */
export function ConfirmDialog({ title, message, confirmLabel, onConfirm, onClose }: Props) {
  const { busy, error, run } = useSubmit()

  async function confirm() {
    await run(async () => {
      await onConfirm()
      onClose()
    })
  }

  return (
    <Modal title={title} onClose={onClose}>
      <p className="mb-4 text-sm text-slate-600">{message}</p>
      <ErrorAlert message={error} />
      <div className="mt-4 flex justify-end gap-3">
        <button type="button" className="btn-secondary" onClick={onClose}>Keep it</button>
        <button type="button" className="btn-danger" disabled={busy} onClick={confirm}>{confirmLabel}</button>
      </div>
    </Modal>
  )
}
