interface Segment {
  value: number
  color: string
}

export default function ProgressRing({
  segments,
  total,
  solved,
}: {
  segments: Segment[]
  total: number
  solved: number
}) {
  const size = 140
  const stroke = 10
  const radius = (size - stroke) / 2
  const circumference = 2 * Math.PI * radius

  let offset = 0
  const arcs = segments.map((seg, i) => {
    const fraction = total > 0 ? seg.value / total : 0
    const dash = fraction * circumference
    const arc = (
      <circle
        key={i}
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke={seg.color}
        strokeWidth={stroke}
        strokeDasharray={`${dash} ${circumference - dash}`}
        strokeDashoffset={-offset}
        strokeLinecap="round"
        transform={`rotate(-90 ${size / 2} ${size / 2})`}
      />
    )
    offset += dash
    return arc
  })

  return (
    <svg width={size} height={size}>
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        className="stroke-ink/10 dark:stroke-paper/10"
        strokeWidth={stroke}
      />
      {arcs}
      <text
        x="50%"
        y="46%"
        textAnchor="middle"
        className="fill-ink dark:fill-paper font-mono"
        style={{ fontSize: 26, fontWeight: 500 }}
      >
        {solved}
      </text>
      <text
        x="50%"
        y="60%"
        textAnchor="middle"
        className="fill-ink/50 dark:fill-paper/50 font-sans"
        style={{ fontSize: 11 }}
      >
        / {total} solved
      </text>
    </svg>
  )
}