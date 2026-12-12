const LOW_STOCK = 10

export function SeatsBadge({ seats }: { seats: number }) {
  const tone =
    seats === 0
      ? 'bg-rose-100 text-rose-800'
      : seats <= LOW_STOCK
        ? 'bg-amber-100 text-amber-800'
        : 'bg-emerald-100 text-emerald-800'
  return (
    <span className={`w-fit rounded-full px-3 py-1 text-xs font-semibold ${tone}`}>
      {seats === 0 ? 'No seats left' : `${seats} ${seats === 1 ? 'seat' : 'seats'} left`}
    </span>
  )
}
