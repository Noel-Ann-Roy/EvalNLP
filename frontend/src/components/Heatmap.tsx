function intensityColor(count: number) {
  if (count === 0) return 'bg-ink/5 dark:bg-paper/5'
  if (count === 1) return 'bg-signal-verified/30'
  if (count <= 3) return 'bg-signal-verified/60'
  return 'bg-signal-verified'
}

export default function Heatmap({ data }: { data: Record<string, number> }) {
  const today = new Date()
  const days: { date: string; count: number }[] = []

  for (let i = 364; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(d.getDate() - i)
    const iso = d.toISOString().split('T')[0]
    days.push({ date: iso, count: data[iso] ?? 0 })
  }

  // Pad the front so the grid starts on a Sunday, matching typical heatmap layouts
  const firstDay = new Date(days[0].date).getDay()
  const padded = Array(firstDay).fill(null).concat(days)

  const weeks: (typeof days[number] | null)[][] = []
  for (let i = 0; i < padded.length; i += 7) {
    weeks.push(padded.slice(i, i + 7))
  }

  const monthLabels: { label: string; weekIndex: number }[] = []
  let lastMonth = -1
  weeks.forEach((week, i) => {
    const firstReal = week.find((d) => d !== null)
    if (firstReal) {
      const month = new Date(firstReal.date).getMonth()
      if (month !== lastMonth) {
        monthLabels.push({ label: new Date(firstReal.date).toLocaleDateString(undefined, { month: 'short' }), weekIndex: i })
        lastMonth = month
      }
    }
  })

  return (
    <div className="overflow-x-auto">
      <div className="inline-flex flex-col gap-1 min-w-max">
        <div className="flex gap-[3px] pl-0 relative h-4">
          {monthLabels.map((m, i) => (
            <span
              key={i}
              className="absolute font-sans text-[10px] text-ink/40 dark:text-paper/40"
              style={{ left: `${m.weekIndex * 13}px` }}
            >
              {m.label}
            </span>
          ))}
        </div>
        <div className="flex gap-[3px]">
          {weeks.map((week, wi) => (
            <div key={wi} className="flex flex-col gap-[3px]">
              {week.map((day, di) =>
                day ? (
                  <div
                    key={di}
                    title={`${day.date}: ${day.count} submission${day.count === 1 ? '' : 's'}`}
                    className={`w-[10px] h-[10px] rounded-sm ${intensityColor(day.count)}`}
                  />
                ) : (
                  <div key={di} className="w-[10px] h-[10px]" />
                )
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}