import { useEffect, useState } from 'react'
import { getStats, getSkillGraph, type SkillGraphEntry } from '../lib/api'

interface Stats {
  full_name: string | null
  email: string
  total_questions_attempted: number
  average_score: number
  domains_attempted: number
}

function masteryColor(percent: number) {
  if (percent >= 80) return 'bg-signal-verified'
  if (percent >= 50) return 'bg-signal-neutral'
  return 'bg-signal-contradicted'
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [skillGraph, setSkillGraph] = useState<SkillGraphEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([getStats(), getSkillGraph()])
      .then(([statsRes, skillRes]) => {
        setStats(statsRes)
        setSkillGraph(skillRes.skill_graph)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load dashboard'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (error) {
    return <div className="p-8 font-sans text-signal-contradicted">{error}</div>
  }

  return (
    <div className="p-8 max-w-3xl">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">
        Welcome{stats?.full_name ? `, ${stats.full_name}` : ''}
      </h1>
      <p className="text-ink/60 dark:text-paper/60 font-sans mt-1">{stats?.email}</p>

      <div className="grid grid-cols-3 gap-6 mt-8 pb-8 border-b border-ink/10 dark:border-paper/10">
        <div>
          <div className="font-mono text-3xl text-ink dark:text-paper">
            {stats?.total_questions_attempted ?? 0}
          </div>
          <div className="text-sm font-sans text-ink/60 dark:text-paper/60 mt-1">
            questions attempted
          </div>
        </div>
        <div>
          <div className="font-mono text-3xl text-ink dark:text-paper">
            {stats ? Math.round(stats.average_score * 100) : 0}%
          </div>
          <div className="text-sm font-sans text-ink/60 dark:text-paper/60 mt-1">
            average score
          </div>
        </div>
        <div>
          <div className="font-mono text-3xl text-ink dark:text-paper">
            {stats?.domains_attempted ?? 0}
          </div>
          <div className="text-sm font-sans text-ink/60 dark:text-paper/60 mt-1">
            domains covered
          </div>
        </div>
      </div>

      <div className="mt-8">
        <h2 className="font-sans text-lg font-medium text-ink dark:text-paper mb-4">
          Skill graph
        </h2>

        {skillGraph.length === 0 ? (
          <p className="font-sans text-sm text-ink/60 dark:text-paper/60">
            Answer your first question to see your skill graph here.
          </p>
        ) : (
          <div className="flex flex-col gap-3">
            {skillGraph.map((entry) => (
              <div key={entry.domain} className="flex items-center gap-4">
                <div className="w-32 shrink-0 font-sans text-sm text-ink dark:text-paper truncate">
                  {entry.domain}
                </div>
                <div className="flex-1 h-2 rounded-full bg-ink/10 dark:bg-paper/10 overflow-hidden">
                  <div
                    className={`h-full rounded-full ${masteryColor(entry.mastery_percent)}`}
                    style={{ width: `${entry.mastery_percent}%` }}
                  />
                </div>
                <div className="w-14 shrink-0 font-mono text-sm text-ink/70 dark:text-paper/70 text-right">
                  {entry.mastery_percent}%
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}