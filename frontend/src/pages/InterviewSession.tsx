import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import { useCameraProctoring } from '../hooks/useCameraProctoring'
import {
  getInterviewCurrent,
  answerInterviewQuestion,
  submitFlag,
  type Question,
} from '../lib/api'
import { useProctoring } from '../hooks/useProctoring'
import { useTheme } from '../context/ThemeContext'


export default function InterviewSession() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()
  const { theme } = useTheme()
  const sid = Number(sessionId)

  const [question, setQuestion] = useState<Question | null>(null)
  const [questionNumber, setQuestionNumber] = useState(1)
  const [answer, setAnswer] = useState('')
  const [code, setCode] = useState('# Write your solution here\n\n')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [startedRequestingFullscreen, setStartedRequestingFullscreen] = useState(false)

  const [combinedFlagCount, setCombinedFlagCount] = useState(0)
  const [combinedLastFlag, setCombinedLastFlag] = useState<string | null>(null)

  function handleAnyFlag(type: string) {
    submitFlag(sid, type)
      .then((res) => setCombinedFlagCount(res.total_flags))
      .catch(() => {})
    setCombinedLastFlag(type)
    setTimeout(() => setCombinedLastFlag((cur) => (cur === type ? null : cur)), 2500)
  }

  const { flagCount, requestFullscreen, exitFullscreen } = useProctoring(sid, !loading && !!question)
  const { videoRef, status: cameraStatus, statusText: cameraStatusText } = useCameraProctoring(
    !loading && !!question && startedRequestingFullscreen,
    (type) => { handleAnyFlag(type); }
  )

  useEffect(() => {
    setCombinedFlagCount(flagCount)
  }, [flagCount])

  useEffect(() => {
    getInterviewCurrent(sid)
      .then((res) => {
        if (res.session_status === 'completed') {
          navigate(`/interview/${sid}/report`, { replace: true })
          return
        }
        setQuestion(res.current_question)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load session'))
      .finally(() => setLoading(false))
  }, [sid, navigate])

  useEffect(() => {
    return () => exitFullscreen()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleEnterFullscreen() {
    await requestFullscreen()
    setStartedRequestingFullscreen(true)
  }

  async function handleSubmit() {
    setSubmitting(true)
    setError(null)
    try {
      const isCoding = question?.question_type === 'coding'
      const res = await answerInterviewQuestion(
        sid,
        isCoding ? undefined : answer,
        isCoding ? code : undefined
      )

      if (res.session_status === 'completed') {
        exitFullscreen()
        navigate(`/interview/${sid}/report`)
        return
      }

      const next = await getInterviewCurrent(sid)
      setQuestion(next.current_question)
      setQuestionNumber((n) => n + 1)
      setAnswer('')
      setCode('# Write your solution here\n\n')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-paper dark:bg-ink flex items-center justify-center">
        <span className="font-sans text-ink/60 dark:text-paper/60">Loading...</span>
      </div>
    )
  }

  if (!question) {
    return (
      <div className="min-h-screen bg-paper dark:bg-ink flex items-center justify-center">
        <span className="font-sans text-signal-contradicted">{error ?? 'No question found.'}</span>
      </div>
    )
  }

  if (!startedRequestingFullscreen) {
    return (
      <div className="min-h-screen bg-paper dark:bg-ink flex items-center justify-center p-8">
        <div className="max-w-sm text-center">
          <h1 className="font-sans text-lg font-medium text-ink dark:text-paper mb-2">
            Ready to begin?
          </h1>
          <p className="font-sans text-sm text-ink/60 dark:text-paper/60 mb-6">
            This session runs in fullscreen. Tab switches, window focus loss, and paste attempts
            will be logged for your report.
          </p>
          <button
            onClick={handleEnterFullscreen}
            className="px-5 py-2.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90"
          >
            Enter fullscreen and begin
          </button>
        </div>
      </div>
    )
  }

  const isCoding = question.question_type === 'coding'

  return (
    <div className="h-screen flex flex-col bg-paper dark:bg-ink">
      {/* Top bar */}
      <div className="flex items-center justify-between px-6 py-3.5 border-b border-ink/10 dark:border-paper/10 shrink-0">
        <div className="flex items-center gap-3">
          <span className="font-sans text-sm font-medium text-ink dark:text-paper">
            Question {questionNumber}
          </span>
          <span className="font-sans text-xs text-ink/40 dark:text-paper/40">
            {question.domain} · {question.question_type === 'coding' ? 'Coding' : question.question_type === 'compare' ? 'Compare' : 'Definition'}
          </span>
        </div>
            <div className="flex items-center gap-3">
            <video ref={videoRef} muted playsInline className="w-16 h-12 rounded-md object-cover bg-ink/10 dark:bg-paper/10" />
            <span className="font-sans text-[10px] text-ink/40 dark:text-paper/40 max-w-[140px]">
            {cameraStatusText}
            </span>
            {combinedFlagCount > 0 && (
            <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-signal-neutral/10 font-sans text-xs text-signal-neutral">
              <span className="w-1.5 h-1.5 rounded-full bg-signal-neutral" />
              {combinedFlagCount} flag{combinedFlagCount === 1 ? '' : 's'}
              {combinedLastFlag && ` · ${combinedLastFlag.replace('_', ' ')}`}
            </span>
          )}
        </div>
      </div>

      {/* Body */}
      <div className={`flex-1 min-h-0 ${isCoding ? 'flex' : 'overflow-y-auto flex justify-center'}`}>
        {isCoding ? (
          <>
            <div className="w-[420px] shrink-0 border-r border-ink/10 dark:border-paper/10 overflow-y-auto p-6">
              <h1 className="font-sans text-lg font-medium text-ink dark:text-paper">{question.title}</h1>
              <p className="font-sans text-sm text-ink/70 dark:text-paper/70 mt-3 leading-relaxed">
                {question.prompt_text}
              </p>
              {question.test_cases && (
                <div className="mt-6">
                  <div className="font-sans text-xs font-medium text-ink/50 dark:text-paper/50 mb-2">
                    Sample test cases
                  </div>
                  <div className="flex flex-col gap-2">
                    {question.test_cases.slice(0, 3).map((tc, i) => (
                      <div key={i} className="rounded-lg bg-ink/[0.03] dark:bg-paper/[0.03] p-3 font-mono text-xs">
                        <div className="text-ink/50 dark:text-paper/50">Input</div>
                        <div className="text-ink dark:text-paper mb-2">{tc.input || '(none)'}</div>
                        <div className="text-ink/50 dark:text-paper/50">Expected output</div>
                        <div className="text-ink dark:text-paper">{tc.expected_output}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="flex-1 flex flex-col min-w-0">
              <div className="flex-1 min-h-0">
                <Editor
                  height="100%"
                  language="python"
                  theme={theme === 'dark' ? 'vs-dark' : 'light'}
                  value={code}
                  onChange={(v) => setCode(v ?? '')}
                  options={{ fontSize: 13, fontFamily: "'JetBrains Mono', monospace", minimap: { enabled: false }, padding: { top: 16 } }}
                />
              </div>
              <div className="border-t border-ink/10 dark:border-paper/10 shrink-0 px-6 py-4">
                {error && <p className="font-sans text-sm text-signal-contradicted mb-3">{error}</p>}
                <button
                  onClick={handleSubmit}
                  disabled={submitting}
                  className="px-5 py-2.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 disabled:opacity-50"
                >
                  {submitting ? 'Submitting...' : 'Submit & continue'}
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="w-full max-w-2xl p-8">
            <h1 className="font-sans text-lg font-medium text-ink dark:text-paper">{question.title}</h1>
            <p className="font-sans text-sm text-ink/70 dark:text-paper/70 mt-3 leading-relaxed">
              {question.prompt_text}
            </p>

            <textarea
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              rows={8}
              placeholder="Write your answer..."
              className="w-full mt-6 px-4 py-3 rounded-lg border border-ink/15 dark:border-paper/15 bg-ink/[0.02] dark:bg-paper/[0.02] text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent resize-none"
            />

            {error && <p className="font-sans text-sm text-signal-contradicted mt-3">{error}</p>}

            <button
              onClick={handleSubmit}
              disabled={submitting}
              className="mt-4 px-5 py-2.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 disabled:opacity-50"
            >
              {submitting ? 'Submitting...' : 'Submit & continue'}
            </button>
          </div>
        )}
      </div>
    </div>
  )
}