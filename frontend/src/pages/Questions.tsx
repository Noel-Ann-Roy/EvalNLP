
import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { getQuestions, type Question } from '../lib/api'

const typeLabels: Record<string, string> = {
  definition: 'Definition',
  compare: 'Compare',
  coding: 'Coding',
  prompt_image: 'Prompt Generation',
}

const typeColors: Record<string, string> = {
  definition: 'text-accent bg-accent/10',
  compare: 'text-signal-neutral bg-signal-neutral/10',
  coding: 'text-signal-verified bg-signal-verified/10',
  prompt_image: 'text-signal-contradicted bg-signal-contradicted/10',
}

export default function Questions() {
  const [questions, setQuestions] = useState<Question[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [domainFilter, setDomainFilter] = useState<string>('all')
  const [typeFilter, setTypeFilter] = useState<string>('all')

  useEffect(() => {
    getQuestions()
      .then(setQuestions)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load questions'))
      .finally(() => setLoading(false))
  }, [])

  const domains = useMemo(
    () => Array.from(new Set(questions.map((q) => q.domain))).sort(),
    [questions]
  )

  const filtered = useMemo(
    () =>
      questions.filter(
        (q) =>
          (domainFilter === 'all' || q.domain === domainFilter) &&
          (typeFilter === 'all' || q.question_type === typeFilter)
      ),
    [questions, domainFilter, typeFilter]
  )

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (error) {
    return <div className="p-8 font-sans text-signal-contradicted">{error}</div>
  }

  return (
    <div className="p-8 max-w-3xl">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">Questions</h1>
      <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mt-1">
        {filtered.length} of {questions.length} questions
      </p>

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
          <option value="prompt_image" className="bg-paper dark:bg-ink text-ink dark:text-paper">Prompt Generation</option>
        </select>
      </div>

      <div className="flex flex-col mt-6 border-t border-ink/10 dark:border-paper/10">
        {filtered.map((q) => (
          <Link
            key={q.id}
            to={`/questions/${q.id}`}
            className="flex items-center justify-between py-4 border-b border-ink/10 dark:border-paper/10 hover:bg-ink/[0.02] dark:hover:bg-paper/[0.02] transition-colors -mx-2 px-2 rounded-lg"
          >
            <div className="min-w-0">
              <div className="font-sans text-sm text-ink dark:text-paper truncate">{q.title}</div>
              <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-0.5">
                {q.domain}
              </div>
            </div>
            <span
              className={`shrink-0 ml-4 px-2 py-1 rounded-md text-xs font-sans font-medium ${typeColors[q.question_type]}`}
            >
              {typeLabels[q.question_type]}
            </span>
          </Link>
        ))}
      </div>
    </div>
  )
}
