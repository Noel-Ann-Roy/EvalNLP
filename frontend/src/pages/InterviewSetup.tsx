import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getQuestions, startInterview } from '../lib/api'

export default function InterviewSetup() {
  const navigate = useNavigate()
  const [domains, setDomains] = useState<string[]>([])
  const [numQuestions, setNumQuestions] = useState(5)
  const [domain, setDomain] = useState('')
  const [timeLimit, setTimeLimit] = useState<number | ''>('')
  const [error, setError] = useState<string | null>(null)
  const [starting, setStarting] = useState(false)

  useEffect(() => {
    getQuestions().then((qs) => {
      setDomains(Array.from(new Set(qs.map((q) => q.domain))).sort())
    })
  }, [])

  async function handleStart() {
    setError(null)
    setStarting(true)
    try {
      const res = await startInterview(
        numQuestions,
        domain || undefined,
        timeLimit === '' ? undefined : timeLimit
      )
      navigate(`/interview/${res.session_id}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start interview')
      setStarting(false)
    }
  }

  const inputClass =
    'w-full px-3 py-2 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent'

  return (
    <div className="p-8 max-w-md">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">Mock interview</h1>
      <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mt-1">
        A timed, proctored session across multiple questions with a full report at the end.
      </p>

      <div className="flex flex-col gap-4 mt-6">
        <div>
          <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">
            Number of questions
          </label>
          <input
            type="number"
            min={1}
            max={20}
            value={numQuestions}
            onChange={(e) => setNumQuestions(Number(e.target.value))}
            className={inputClass}
          />
        </div>

        <div>
          <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">
            Domain (optional — defaults to your weakest)
          </label>
          <select value={domain} onChange={(e) => setDomain(e.target.value)} className={inputClass}>
            <option value="" className="bg-paper dark:bg-ink text-ink dark:text-paper">Auto (weakest domain)</option>
            {domains.map((d) => (
              <option key={d} value={d} className="bg-paper dark:bg-ink text-ink dark:text-paper">
                {d}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">
            Time limit per question, seconds (optional)
          </label>
          <input
            type="number"
            min={10}
            placeholder="No limit"
            value={timeLimit}
            onChange={(e) => setTimeLimit(e.target.value === '' ? '' : Number(e.target.value))}
            className={inputClass}
          />
        </div>

        <div className="mt-2 p-3 rounded-lg bg-signal-neutral/10 border border-signal-neutral/20">
          <p className="font-sans text-xs text-ink/70 dark:text-paper/70">
            This session will request fullscreen and monitor tab switches, window focus, and paste
            attempts. These are logged and shown in your report at the end.
          </p>
        </div>

        {error && <p className="font-sans text-sm text-signal-contradicted">{error}</p>}

        <button
          onClick={handleStart}
          disabled={starting}
          className="mt-2 py-2.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {starting ? 'Starting...' : 'Start interview'}
        </button>
      </div>
    </div>
  )
}