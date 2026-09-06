import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getHistoryDetail, type EvaluationDetail } from '../lib/api'

const statusStyles: Record<string, { color: string; label: string }> = {
  entailed: { color: 'text-signal-verified', label: 'Correct' },
  contradicted: { color: 'text-signal-contradicted', label: 'Contradicted' },
  omitted: { color: 'text-ink/40 dark:text-paper/40', label: 'Missing' },
  neutral: { color: 'text-signal-neutral', label: 'Unclear' },
}

function formatDate(iso: string) {
  const d = new Date(iso)
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' }) +
    ' · ' +
    d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })
}

export default function HistoryDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [detail, setDetail] = useState<EvaluationDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    getHistoryDetail(Number(id))
      .then(setDetail)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (error || !detail) {
    return <div className="p-8 font-sans text-signal-contradicted">{error ?? 'Not found'}</div>
  }

  return (
    <div className="p-8 max-w-2xl">
      <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mb-2">
        {detail.domain} · {detail.question_type === 'coding' ? 'Coding' : detail.question_type === 'compare' ? 'Compare' : 'Definition'} · {formatDate(detail.created_at)}
      </div>
      <h1 className="font-sans text-xl font-medium text-ink dark:text-paper">{detail.question_title}</h1>
      <p className="font-sans text-sm text-ink/70 dark:text-paper/70 mt-3 leading-relaxed">
        {detail.prompt_text}
      </p>

      <div className="mt-6">
        <div className="font-sans text-xs font-medium text-ink/50 dark:text-paper/50 mb-2">
          Your submission
        </div>
        {detail.submitted_code ? (
          <pre className="w-full px-4 py-3 rounded-lg border border-ink/15 dark:border-paper/15 bg-ink/[0.03] dark:bg-paper/[0.03] font-mono text-xs text-ink dark:text-paper overflow-x-auto whitespace-pre-wrap">
            {detail.submitted_code}
          </pre>
        ) : (
          <div className="w-full px-4 py-3 rounded-lg border border-ink/15 dark:border-paper/15 bg-ink/[0.03] dark:bg-paper/[0.03] font-sans text-sm text-ink dark:text-paper">
            {detail.answer_text || '(no answer recorded)'}
          </div>
        )}
      </div>

      <div className="mt-8 pt-8 border-t border-ink/10 dark:border-paper/10">
        <div className="flex items-baseline gap-2 mb-6">
          <span className="font-mono text-3xl text-ink dark:text-paper">
            {Math.round(detail.score * 100)}%
          </span>
          <span className="font-sans text-sm text-ink/60 dark:text-paper/60">score</span>
        </div>

        {detail.concept_results && (
          <div className="flex flex-col gap-3">
            {detail.concept_results.map((c, i) => {
              const style = statusStyles[c.status] ?? statusStyles.neutral
              return (
                <div key={i} className="flex items-start gap-3">
                  <span className={`font-sans text-xs font-medium shrink-0 mt-0.5 ${style.color}`}>
                    {style.label}
                  </span>
                  <span className="font-sans text-sm text-ink/80 dark:text-paper/80">
                    {c.concept}
                  </span>
                </div>
              )
            })}
          </div>
        )}

        <button
          onClick={() => navigate('/history')}
          className="mt-8 px-4 py-2 rounded-lg border border-ink/15 dark:border-paper/15 text-ink dark:text-paper font-sans text-sm hover:bg-ink/5 dark:hover:bg-paper/5 transition-colors"
        >
          Back to history
        </button>
      </div>
    </div>
  )
}