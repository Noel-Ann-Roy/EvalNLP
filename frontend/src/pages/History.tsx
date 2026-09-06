import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { getHistory, type EvaluationHistoryItem } from '../lib/api'

const typeLabels: Record<string, string> = {
  definition: 'Definition',
  compare: 'Compare',
  coding: 'Coding',
}

function scoreColor(score: number) {
  if (score >= 0.8) return 'text-signal-verified'
  if (score >= 0.5) return 'text-signal-neutral'
  return 'text-signal-contradicted'
}

function formatDate(iso: string) {
  const d = new Date(iso)
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' }) +
    ' · ' +
    d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
}

export default function History() {
  const [items, setItems] = useState<EvaluationHistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [domainFilter, setDomainFilter] = useState<string>('all')
  const [typeFilter, setTypeFilter] = useState<string>('all')

  useEffect(() => {
    getHistory()
      .then(setItems)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load history'))
      .finally(() => setLoading(false))
  }, [])

  const domains = useMemo(
    () => Array.from(new Set(items.map((i) => i.domain))).sort(),
    [items]
  )

  const filtered = useMemo(
    () =>
      items.filter(
        (i) =>
          (domainFilter === 'all' || i.domain === domainFilter) &&
          (typeFilter === 'all' || i.question_type === typeFilter)
      ),
    [items, domainFilter, typeFilter]
  )

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (error) {
    return <div className="p-8 font-sans text-signal-contradicted">{error}</div>
  }

  return (
    <div className="p-8 max-w-3xl">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">History</h1>
      <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mt-1">
        {filtered.length} of {items.length} attempts
      </p>

      {items.length > 0 && (
        <div className="flex gap-3 mt-6">
          <select
            value={domainFilter}
            onChange={(e) => setDomainFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent"
          >
            <option value="all" className="bg-paper dark:bg-ink text-ink dark:text-paper">All domains</option>
            {domains.map((d) => (
              <option key={d} value={d} className="bg-paper dark:bg-ink text-ink dark:text-paper">
                {d}
              </option>
            ))}
          </select>

          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent"
          >
            <option value="all" className="bg-paper dark:bg-ink text-ink dark:text-paper">All types</option>
            <option value="definition" className="bg-paper dark:bg-ink text-ink dark:text-paper">Definition</option>
            <option value="compare" className="bg-paper dark:bg-ink text-ink dark:text-paper">Compare</option>
            <option value="coding" className="bg-paper dark:bg-ink text-ink dark:text-paper">Coding</option>
          </select>
        </div>
      )}

      {items.length === 0 ? (
        <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mt-8">
          You haven't attempted any questions yet.{' '}
          <Link to="/questions" className="text-accent hover:underline">
            Browse questions
          </Link>
        </p>
      ) : (
        <div className="flex flex-col mt-6 border-t border-ink/10 dark:border-paper/10">
          {filtered.map((item) => (
            <Link
              key={item.evaluation_id}
              to={`/history/${item.evaluation_id}`}
              className="flex items-center justify-between py-4 border-b border-ink/10 dark:border-paper/10 hover:bg-ink/[0.02] dark:hover:bg-paper/[0.02] transition-colors -mx-2 px-2 rounded-lg"
            >
              <div className="min-w-0">
                <div className="font-sans text-sm text-ink dark:text-paper truncate">
                  {item.question_title}
                </div>
                <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-0.5">
                  {item.domain} · {typeLabels[item.question_type] ?? item.question_type} ·{' '}
                  {formatDate(item.created_at)}
                </div>
              </div>
              <span className={`shrink-0 ml-4 font-mono text-sm font-medium ${scoreColor(item.score)}`}>
                {Math.round(item.score * 100)}%
              </span>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}