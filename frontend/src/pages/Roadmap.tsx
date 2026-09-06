import { useEffect, useState } from 'react'
import { getRoadmap, type RoadmapWeek } from '../lib/api'

export default function Roadmap() {
  const [weeks, setWeeks] = useState<RoadmapWeek[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    getRoadmap()
      .then((res) => setWeeks(res.roadmap))
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load roadmap'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (error) {
    return <div className="p-8 font-sans text-signal-contradicted">{error}</div>
  }

  return (
    <div className="p-8 max-w-2xl">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">Roadmap</h1>
      <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mt-1">
        A personalized study plan built from your knowledge gaps.
      </p>

      {weeks.length === 0 ? (
        <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mt-8">
          No gaps detected yet. Keep answering questions, and any concepts you miss or get
          wrong will show up here as a focused study plan.
        </p>
      ) : (
        <div className="mt-8 flex flex-col gap-8">
          {weeks.map((week) => (
            <div key={week.week}>
              <h2 className="font-sans text-sm font-medium text-accent uppercase tracking-wide mb-4">
                Week {week.week}
              </h2>

              <div className="flex flex-col gap-5">
                {week.focus_concepts.map((item, i) => (
                  <div key={i} className="rounded-lg border border-ink/10 dark:border-paper/10 p-4">
                    <div className="flex items-baseline justify-between gap-3">
                      <span className="font-sans text-sm font-medium text-ink dark:text-paper">
                        {item.concept}
                      </span>
                      <span className="font-sans text-xs text-ink/40 dark:text-paper/40 shrink-0">
                        {item.domain}
                      </span>
                    </div>

                    <p className="font-sans text-xs text-ink/60 dark:text-paper/60 mt-1">
                      {item.reason}
                    </p>

                    <div className="flex flex-col gap-1.5 mt-3">
                      {item.resources.map((resource, j) => (
                        <a
                          key={j}
                          href={resource.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="font-sans text-xs text-accent hover:underline"
                        >
                          {resource.title}
                        </a>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}