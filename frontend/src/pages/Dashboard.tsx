import { useEffect, useState } from 'react'
import { getStats, getSkillGraph, getHistory, type SkillGraphEntry, type EvaluationHistoryItem } from '../lib/api'

interface Stats {
  full_name: string | null
  email: string
  average_score: number
  domains_attempted: number
}

function masteryColor(percent: number) {
  if (percent >= 80) return 'bg-signal-verified'
  if (percent >= 50) return 'bg-signal-neutral'
  return 'bg-signal-contradicted'
}

const typeLabels: Record<string, string> = {
  definition: 'Definition',
  compare: 'Compare',
  coding: 'Coding',
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [skillGraph, setSkillGraph] = useState<SkillGraphEntry[]>([])
  const [history, setHistory] = useState<EvaluationHistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showTooltip, setShowTooltip] = useState(false)

  useEffect(() => {
    Promise.all([getStats(), getSkillGraph(), getHistory()])
      .then(([statsRes, skillRes, historyRes]) => {
        setStats(statsRes)
        setSkillGraph(skillRes.skill_graph)
        setHistory(historyRes)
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

  // Deduplicate by question_id to get unique questions attempted, keeping each
  // question's type so we can break the count down by type in the tooltip.
  const uniqueQuestions = new Map<number, string>()
  for (const item of history) {
    if (!uniqueQuestions.has(item.question_id)) {
      uniqueQuestions.set(item.question_id, item.question_type)
    }
  }
  const uniqueCount = uniqueQuestions.size

  const typeCounts: Record<string, number> = {}
  for (const type of uniqueQuestions.values()) {
    typeCounts[type] = (typeCounts[type] ?? 0) + 1
  }

  return (
    <div className="p-8 max-w-3xl">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">
        Welcome{stats?.full_name ? `, ${stats.full_name}` : ''}
      </h1>
      <p className="text-ink/60 dark:text-paper/60 font-sans mt-1">{stats?.email}</p>

      <div className="grid grid-cols-3 gap-6 mt-8 pb-8 border-b border-ink/10 dark:border-paper/10">
        <div
          className="relative"
          onMouseEnter={() => setShowTooltip(true)}
          onMouseLeave={() => setShowTooltip(false)}
        >
          <div className="font-mono text-3xl text-ink dark:text-paper cursor-default">
            {uniqueCount}
          </div>
          <div className="text-sm font-sans text-ink/60 dark:text-paper/60 mt-1">
            questions attempted
          </div>

          {showTooltip && uniqueCount > 0 && (
            <div className="absolute left-0 top-full mt-2 z-10 min-w-[180px] rounded-lg border border-ink/10 dark:border-paper/10 bg-paper dark:bg-ink shadow-lg px-3 py-2.5">
              <div className="flex flex-col gap-1">
                {Object.entries(typeCounts).map(([type, count]) => (
                  <div key={type} className="flex items-center justify-between gap-4">
                    <span className="font-sans text-xs text-ink/60 dark:text-paper/60">
                      {typeLabels[type] ?? type}
                    </span>
                    <span className="font-mono text-xs text-ink dark:text-paper">{count}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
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