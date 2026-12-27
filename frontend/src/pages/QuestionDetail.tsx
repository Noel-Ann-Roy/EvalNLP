
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  getQuestion,
  evaluateAnswer,
  type Question,
  type EvaluationResult,
} from '../lib/api'

const statusStyles: Record<string, { color: string; label: string }> = {
  entailed: { color: 'text-signal-verified', label: 'Correct' },
  contradicted: { color: 'text-signal-contradicted', label: 'Contradicted' },
  omitted: { color: 'text-ink/40 dark:text-paper/40', label: 'Missing' },
  neutral: { color: 'text-signal-neutral', label: 'Unclear' },
}

export default function QuestionDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [question, setQuestion] = useState<Question | null>(null)
  const [answer, setAnswer] = useState('')
  const [result, setResult] = useState<EvaluationResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    getQuestion(Number(id))
      .then((q) => {
        if (q.question_type === 'prompt_image') {
          navigate(`/questions/${id}/prompt`, { replace: true })
          return
        }
        if (q.question_type === 'coding') {
          navigate(`/questions/${id}/code`, { replace: true })
          return
        }
        setQuestion(q)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load question'))
      .finally(() => setLoading(false))
  }, [id, navigate])

  async function handleSubmit() {
    if (!question || !answer.trim()) return
    setSubmitting(true)
    setError(null)
    try {
      const res = await evaluateAnswer(question.id, answer)
      setResult(res)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to evaluate answer')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (!question) {
    return <div className="p-8 font-sans text-signal-contradicted">Question not found.</div>
  }

  return (
    <div className="p-8 max-w-2xl">
      <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mb-2">
        {question.domain} · {question.question_type === 'compare' ? 'Compare' : 'Definition'}
      </div>
      <h1 className="font-sans text-xl font-medium text-ink dark:text-paper">{question.title}</h1>
      <p className="font-sans text-sm text-ink/70 dark:text-paper/70 mt-3 leading-relaxed">
        {question.prompt_text}
      </p>

      <textarea
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        rows={6}
        placeholder="Write your answer..."
        disabled={!!result}
        className="w-full mt-6 px-4 py-3 rounded-lg border border-ink/15 dark:border-paper/15 bg-transparent text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent transition-colors disabled:opacity-60 resize-none"
      />

      {error && <p className="font-sans text-sm text-signal-contradicted mt-2">{error}</p>}

      {!result && (
        <button
          onClick={handleSubmit}
          disabled={submitting || !answer.trim()}
          className="mt-4 px-5 py-2.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {submitting ? 'Evaluating...' : 'Submit answer'}
        </button>
      )}

      {result && (
        <div className="mt-8 pt-8 border-t border-ink/10 dark:border-paper/10">
          <div className="flex items-baseline gap-2 mb-6">
            <span className="font-mono text-3xl text-ink dark:text-paper">
              {Math.round(result.score * 100)}%
            </span>
            <span className="font-sans text-sm text-ink/60 dark:text-paper/60">score</span>
          </div>

          <div className="flex flex-col gap-3">
            {result.concept_results.map((c, i) => {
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

          <button
            onClick={() => navigate('/questions')}
            className="mt-8 px-4 py-2 rounded-lg border border-ink/15 dark:border-paper/15 text-ink dark:text-paper font-sans text-sm hover:bg-ink/5 dark:hover:bg-paper/5 transition-colors"
          >
            Back to questions
          </button>
        </div>
      )}
    </div>
  )
}
