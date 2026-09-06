import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import { getQuestion, submitCode, type Question, type CodeEvaluationResult } from '../lib/api'
import { useTheme } from '../context/ThemeContext'

const STARTER_CODE = '# Read input with input(), print output with print()\n\n'

const LANGUAGES = [
  { id: 'python', label: 'Python', available: true },
  { id: 'javascript', label: 'JavaScript', available: false },
  { id: 'java', label: 'Java', available: false },
  { id: 'cpp', label: 'C++', available: false },
]

export default function CodingQuestion() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { theme } = useTheme()
  const [question, setQuestion] = useState<Question | null>(null)
  const [code, setCode] = useState(STARTER_CODE)
  const [result, setResult] = useState<CodeEvaluationResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [comingSoonMsg, setComingSoonMsg] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    getQuestion(Number(id))
      .then((q) => {
        if (q.question_type !== 'coding') {
          navigate(`/questions/${id}`, { replace: true })
          return
        }
        setQuestion(q)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load question'))
      .finally(() => setLoading(false))
  }, [id, navigate])

  function handleLanguageClick(lang: (typeof LANGUAGES)[number]) {
    if (!lang.available) {
      setComingSoonMsg(`${lang.label} — available in a future update`)
      setTimeout(() => setComingSoonMsg(null), 2500)
    }
  }

  async function handleRun() {
    if (!question) return
    setRunning(true)
    setError(null)
    try {
      const res = await submitCode(question.id, code)
      setResult(res)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run code')
    } finally {
      setRunning(false)
    }
  }

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (!question) {
    return <div className="p-8 font-sans text-signal-contradicted">Question not found.</div>
  }

  return (
    <div className="h-screen flex">
      {/* Left: problem statement */}
      <div className="w-[420px] shrink-0 border-r border-ink/10 dark:border-paper/10 overflow-y-auto p-6">
        <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mb-2">
          {question.domain} · Coding
        </div>
        <h1 className="font-sans text-lg font-medium text-ink dark:text-paper">
          {question.title}
        </h1>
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
                <div
                  key={i}
                  className="rounded-lg bg-ink/[0.03] dark:bg-paper/[0.03] p-3 font-mono text-xs"
                >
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

      {/* Right: editor + results */}
      <div className="flex-1 flex flex-col min-w-0">
        <div className="flex items-center gap-1 px-4 py-2 border-b border-ink/10 dark:border-paper/10 shrink-0 relative">
          {LANGUAGES.map((lang) => (
            <button
              key={lang.id}
              onClick={() => handleLanguageClick(lang)}
              className={`px-3 py-1 rounded-md font-sans text-xs font-medium transition-colors ${
                lang.available
                  ? 'bg-accent/10 text-accent'
                  : 'text-ink/30 dark:text-paper/30 hover:text-ink/50 dark:hover:text-paper/50 cursor-default'
              }`}
            >
              {lang.label}
            </button>
          ))}

          {comingSoonMsg && (
            <span className="ml-2 font-sans text-xs text-ink/50 dark:text-paper/50">
              {comingSoonMsg}
            </span>
          )}
        </div>

        <div className="flex-1 min-h-0">
          <Editor
            height="100%"
            language="python"
            theme={theme === 'dark' ? 'vs-dark' : 'light'}
            value={code}
            onChange={(value) => setCode(value ?? '')}
            options={{
              fontSize: 13,
              fontFamily: "'JetBrains Mono', monospace",
              minimap: { enabled: false },
              scrollBeyondLastLine: false,
              padding: { top: 16 },
            }}
          />
        </div>

        <div className="border-t border-ink/10 dark:border-paper/10 shrink-0">
          <div className="flex items-center justify-between px-4 py-3">
            <span className="font-sans text-xs text-ink/50 dark:text-paper/50">
              {result ? `${result.passed} / ${result.total} test cases passed` : 'Run your code against all test cases'}
            </span>
            <button
              onClick={handleRun}
              disabled={running}
              className="px-4 py-1.5 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              {running ? 'Running...' : 'Run code'}
            </button>
          </div>

          {error && (
            <p className="px-4 pb-3 font-sans text-sm text-signal-contradicted">{error}</p>
          )}

          {result && (
            <div className="max-h-64 overflow-y-auto border-t border-ink/10 dark:border-paper/10 bg-ink/[0.02] dark:bg-paper/[0.02] font-mono text-xs">
              {result.results.map((r) => (
                <div
                  key={r.test_case_index}
                  className="px-4 py-2.5 border-b border-ink/5 dark:border-paper/5 last:border-b-0"
                >
                  <div className="flex items-center gap-2 mb-1">
                    <span
                      className={
                        r.status === 'passed'
                          ? 'text-signal-verified'
                          : 'text-signal-contradicted'
                      }
                    >
                      {r.status === 'passed' ? 'Passed' : r.status.replace('_', ' ')}
                    </span>
                    <span className="text-ink/40 dark:text-paper/40">
                      Test case {r.test_case_index + 1}
                    </span>
                  </div>
                  {r.status !== 'passed' && (
                    <div className="text-ink/60 dark:text-paper/60 pl-0">
                      expected: {r.expected_output} · got: {r.actual_output || '(empty)'}
                      {r.stderr && <div className="text-signal-contradicted mt-1">{r.stderr}</div>}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

