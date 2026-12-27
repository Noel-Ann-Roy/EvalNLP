import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  assetUrl,
  createPromptAttempt,
  getPromptAttempt,
  getPromptState,
  type PromptAttempt,
  type PromptState,
} from '../lib/api'

const POLL_MS = 2000
const GIVE_UP_AFTER_MS = 11 * 60 * 1000
const MIN_PROMPT_LENGTH = 3
const MAX_PROMPT_LENGTH = 300

function matchColor(percent: number) {
  if (percent >= 80) return 'text-signal-verified'
  if (percent >= 50) return 'text-signal-neutral'
  return 'text-signal-contradicted'
}

function progressMessage(seconds: number) {
  if (seconds < 8) return 'Sending your prompt to the image model...'
  if (seconds < 60) return 'Generating your image. This runs on a CPU, so it takes a little while.'
  return 'Still working. The first image after the server restarts has to load the models, which can take a couple of minutes.'
}

function Spinner() {
  return (
    <span className="inline-block w-3.5 h-3.5 rounded-full border-2 border-accent border-t-transparent animate-spin" />
  )
}

function AttemptCard({ attempt, isBest }: { attempt: PromptAttempt; isBest: boolean }) {
  const src = assetUrl(attempt.image_url)

  return (
    <div
      className={`rounded-xl border overflow-hidden ${
        isBest ? 'border-accent/40 bg-accent/5' : 'border-ink/10 dark:border-paper/10'
      }`}
    >
      <div className="aspect-square bg-ink/5 dark:bg-paper/5 flex items-center justify-center">
        {attempt.status === 'pending' ? (
          <div className="flex items-center gap-2 font-sans text-xs text-ink/60 dark:text-paper/60">
            <Spinner />
            Generating...
          </div>
        ) : attempt.status === 'failed' ? (
          <p className="px-4 text-center font-sans text-xs text-signal-contradicted">
            {attempt.error ?? 'Generation failed. This try was not counted.'}
          </p>
        ) : src ? (
          <img
            src={src}
            alt={`Try ${attempt.attempt_number}`}
            className="w-full h-full object-cover"
          />
        ) : null}
      </div>

      <div className="p-3">
        <div className="flex items-center justify-between gap-2">
          <span className="font-sans text-xs text-ink/50 dark:text-paper/50">
            {attempt.status === 'failed' ? 'Failed (not counted)' : `Try ${attempt.attempt_number}`}
            {isBest && <span className="ml-2 font-medium text-accent">Best</span>}
          </span>
          {attempt.status === 'done' && attempt.match_percent !== null && (
            <span className={`font-mono text-sm font-medium ${matchColor(attempt.match_percent)}`}>
              {Math.round(attempt.match_percent)}%
            </span>
          )}
        </div>
        <p
          className="font-sans text-xs text-ink/70 dark:text-paper/70 mt-1.5 line-clamp-3"
          title={attempt.prompt_text}
        >
          {attempt.prompt_text}
        </p>
      </div>
    </div>
  )
}

export default function PromptChallenge() {
  const { id } = useParams<{ id: string }>()
  const questionId = Number(id)
  const invalid = !Number.isFinite(questionId)

  const [state, setState] = useState<PromptState | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [prompt, setPrompt] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [pendingId, setPendingId] = useState<number | null>(null)
  const [pendingSince, setPendingSince] = useState<number | null>(null)
  const [elapsed, setElapsed] = useState(0)

  // Load the question and the student's earlier tries. If a try is still generating
  // (e.g. the page was refreshed), pick polling back up.
  useEffect(() => {
    if (invalid) return
    let cancelled = false
    getPromptState(questionId)
      .then((s) => {
        if (cancelled) return
        setState(s)
        const pending = s.attempts.find((a) => a.status === 'pending')
        if (pending) {
          setPendingSince(Date.now())
          setPendingId(pending.id)
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load question')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [questionId, invalid])

  // Check the server every 2 seconds while a try is generating.
  useEffect(() => {
    if (pendingId === null) return
    const attemptId = pendingId
    const startedAt = Date.now()
    let cancelled = false
    let timer: number | undefined
    let failures = 0

    function finish(fresh: PromptState | null, message: string | null) {
      setPendingId(null)
      setPendingSince(null)
      if (fresh) setState(fresh)
      setError(message)
    }

    async function tick() {
      try {
        const attempt = await getPromptAttempt(attemptId)
        if (cancelled) return
        if (attempt.status !== 'pending') {
          const fresh = await getPromptState(questionId)
          if (!cancelled) finish(fresh, null)
          return
        }
        failures = 0
        if (Date.now() - startedAt > GIVE_UP_AFTER_MS) {
          const fresh = await getPromptState(questionId)
          if (!cancelled) {
            finish(fresh, 'This is taking much longer than expected. Refresh the page in a minute to see whether it finished.')
          }
          return
        }
      } catch {
        if (cancelled) return
        failures += 1
        if (failures >= 5) {
          finish(null, 'Lost contact with the server while your image was generating. Refresh the page to check the result.')
          return
        }
      }
      timer = window.setTimeout(tick, POLL_MS)
    }

    timer = window.setTimeout(tick, POLL_MS)
    return () => {
      cancelled = true
      window.clearTimeout(timer)
    }
  }, [pendingId, questionId])

  // Seconds counter for the progress message.
  useEffect(() => {
    if (pendingSince === null) return
    const t = window.setInterval(() => {
      setElapsed(Math.floor((Date.now() - pendingSince) / 1000))
    }, 1000)
    return () => window.clearInterval(t)
  }, [pendingSince])

  const attempts = state?.attempts ?? []
  const used = attempts.filter((a) => a.status !== 'failed').length
  const maxAttempts = state?.max_attempts ?? 0
  const remaining = Math.max(0, maxAttempts - used)
  const hasPending = attempts.some((a) => a.status === 'pending')
  const best = attempts.reduce<PromptAttempt | null>((acc, a) => {
    if (a.status !== 'done' || a.match_percent === null) return acc
    if (acc === null || a.match_percent > (acc.match_percent ?? 0)) return a
    return acc
  }, null)
  const gallery = [...attempts].sort((a, b) => b.id - a.id)
  const canSubmit =
    !submitting && !hasPending && remaining > 0 && prompt.trim().length >= MIN_PROMPT_LENGTH

  async function handleSubmit() {
    if (!canSubmit) return
    setSubmitting(true)
    setError(null)
    try {
      const attempt = await createPromptAttempt(questionId, prompt.trim())
      setState((prev) => (prev ? { ...prev, attempts: [...prev.attempts, attempt] } : prev))
      setElapsed(0)
      setPendingSince(Date.now())
      setPendingId(attempt.id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit your prompt')
      // Re-sync with the server (e.g. another tab already started a try).
      try {
        const fresh = await getPromptState(questionId)
        setState(fresh)
        const pending = fresh.attempts.find((a) => a.status === 'pending')
        if (pending) {
          setElapsed(0)
          setPendingSince(Date.now())
          setPendingId(pending.id)
        }
      } catch {
        // keep the error shown above
      }
    } finally {
      setSubmitting(false)
    }
  }

  if (invalid) {
    return <div className="p-8 font-sans text-signal-contradicted">Question not found.</div>
  }

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (!state) {
    return (
      <div className="p-8 font-sans text-signal-contradicted">{error ?? 'Question not found.'}</div>
    )
  }

  const referenceSrc = assetUrl(state.reference_image)
  const isGenerating = pendingId !== null || hasPending

  return (
    <div className="p-8 max-w-4xl">
      <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mb-2">
        Prompt Generation &middot; Prompt challenge
      </div>
      <h1 className="font-sans text-xl font-medium text-ink dark:text-paper">{state.title}</h1>
      <p className="font-sans text-sm text-ink/70 dark:text-paper/70 mt-3 leading-relaxed max-w-2xl">
        {state.prompt_text}
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mt-8">
        <div>
          <div className="font-sans text-xs font-medium text-ink/50 dark:text-paper/50 mb-2">
            Reference image
          </div>
          {referenceSrc ? (
            <img
              src={referenceSrc}
              alt="Reference to recreate"
              className="w-full aspect-square object-cover rounded-xl border border-ink/10 dark:border-paper/10"
            />
          ) : (
            <div className="w-full aspect-square rounded-xl border border-ink/10 dark:border-paper/10 flex items-center justify-center font-sans text-sm text-ink/40 dark:text-paper/40">
              No reference image
            </div>
          )}
        </div>

        <div className="flex flex-col">
          <div className="grid grid-cols-2 gap-4">
            <div className="rounded-xl border border-ink/10 dark:border-paper/10 p-4">
              <div className="font-mono text-2xl text-ink dark:text-paper">
                {remaining}/{maxAttempts}
              </div>
              <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">tries left</div>
            </div>
            <div className="rounded-xl border border-ink/10 dark:border-paper/10 p-4">
              <div
                className={`font-mono text-2xl ${
                  best && best.match_percent !== null
                    ? matchColor(best.match_percent)
                    : 'text-ink/30 dark:text-paper/30'
                }`}
              >
                {best && best.match_percent !== null ? `${Math.round(best.match_percent)}%` : '--'}
              </div>
              <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">best match</div>
            </div>
          </div>

          <label className="font-sans text-xs font-medium text-ink/50 dark:text-paper/50 mt-6 mb-2">
            Your prompt
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            rows={5}
            maxLength={MAX_PROMPT_LENGTH}
            disabled={isGenerating || remaining === 0}
            placeholder="Describe the image you see..."
            className="w-full px-4 py-3 rounded-lg border border-ink/15 dark:border-paper/15 bg-transparent text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent transition-colors disabled:opacity-60 resize-none"
          />
          <div className="mt-1 font-sans text-xs text-ink/40 dark:text-paper/40 text-right">
            {prompt.length}/{MAX_PROMPT_LENGTH}
          </div>

          {error && <p className="font-sans text-sm text-signal-contradicted mt-2">{error}</p>}

          {isGenerating && (
            <div className="mt-3 p-3 rounded-lg bg-signal-neutral/10 border border-signal-neutral/20">
              <div className="flex items-center gap-2 font-sans text-xs text-ink/70 dark:text-paper/70">
                <Spinner />
                <span>{progressMessage(elapsed)}</span>
                <span className="ml-auto font-mono text-ink/50 dark:text-paper/50">{elapsed}s</span>
              </div>
            </div>
          )}

          <button
            onClick={handleSubmit}
            disabled={!canSubmit}
            className="mt-4 px-5 py-2.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            {isGenerating
              ? 'Generating...'
              : submitting
                ? 'Sending...'
                : remaining === 0
                  ? 'No tries left'
                  : 'Generate image'}
          </button>

          <p className="mt-3 font-sans text-xs text-ink/40 dark:text-paper/40">
            Tries that fail on the server are not counted.
          </p>

          {remaining === 0 && !isGenerating && (
            <p className="mt-3 font-sans text-sm text-ink/70 dark:text-paper/70">
              You have used all your tries.
              {best && best.match_percent !== null
                ? ` Your best match was ${Math.round(best.match_percent)}%.`
                : ''}
            </p>
          )}
        </div>
      </div>

      {gallery.length > 0 && (
        <div className="mt-10 pt-8 border-t border-ink/10 dark:border-paper/10">
          <h2 className="font-sans text-lg font-medium text-ink dark:text-paper mb-4">
            Your attempts
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
            {gallery.map((a) => (
              <AttemptCard key={a.id} attempt={a} isBest={best !== null && a.id === best.id} />
            ))}
          </div>
        </div>
      )}

      <Link
        to="/questions"
        className="inline-block mt-10 px-4 py-2 rounded-lg border border-ink/15 dark:border-paper/15 text-ink dark:text-paper font-sans text-sm hover:bg-ink/5 dark:hover:bg-paper/5 transition-colors"
      >
        Back to questions
      </Link>
    </div>
  )
}