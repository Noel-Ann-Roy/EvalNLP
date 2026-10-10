import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getInterviewReportFull, type InterviewReportFull } from '../lib/api'

function scoreColor(score: number) {
  if (score >= 0.8) return 'text-signal-verified'
  if (score >= 0.5) return 'text-signal-neutral'
  return 'text-signal-contradicted'
}

function masteryColor(percent: number) {
  if (percent >= 80) return 'bg-signal-verified'
  if (percent >= 50) return 'bg-signal-neutral'
  return 'bg-signal-contradicted'
}

export default function InterviewReport() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const [report, setReport] = useState<InterviewReportFull | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!sessionId) return
    getInterviewReportFull(Number(sessionId)).then(setReport).finally(() => setLoading(false))
  }, [sessionId])

  if (loading) {
    return (
      <div className="min-h-screen w-full bg-paper dark:bg-ink flex items-center justify-center">
        <span className="font-sans text-ink/60 dark:text-paper/60">Loading...</span>
      </div>
    )
  }

  if (!report) {
    return (
      <div className="min-h-screen w-full bg-paper dark:bg-ink flex items-center justify-center">
        <span className="font-sans text-signal-contradicted">Report not found.</span>
      </div>
    )
  }

  const domainEntries = Object.entries(report.domain_breakdown)

  return (
    <div className="min-h-screen w-full bg-paper dark:bg-ink">
      <div className="max-w-4xl mx-auto p-8">
        <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">Interview report</h1>

        {/* Summary strip */}
        <div className="grid grid-cols-4 gap-6 mt-6 pb-8 border-b border-ink/10 dark:border-paper/10">
          <div>
            <div className={`font-mono text-3xl ${scoreColor(report.average_score)}`}>
              {Math.round(report.average_score * 100)}%
            </div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">average score</div>
          </div>
          <div>
            <div className="font-mono text-3xl text-ink dark:text-paper">{report.questions_attempted}</div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">questions</div>
          </div>
          <div>
            <div className="font-mono text-3xl text-ink dark:text-paper">
              {report.duration_seconds ? Math.round(report.duration_seconds / 60) : 0}
            </div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">minutes</div>
          </div>
          <div>
            <div className={`font-mono text-3xl ${report.total_flags === 0 ? 'text-signal-verified' : 'text-signal-neutral'}`}>
              {report.total_flags}
            </div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">
              flag{report.total_flags === 1 ? '' : 's'}
            </div>
          </div>
        </div>

        {/* Two-column body */}
        <div className="grid grid-cols-2 gap-10 mt-8">
          {/* Left column */}
          <div>
            <h2 className="font-sans text-sm font-medium text-ink dark:text-paper mb-3">Per-question results</h2>
            <div className="flex flex-col gap-2 mb-8">
              {report.question_results.map((q, i) => (
                <div key={i} className="flex items-center justify-between py-2 border-b border-ink/5 dark:border-paper/5">
                  <div className="min-w-0">
                    <div className="font-sans text-sm text-ink dark:text-paper truncate">{q.question_title}</div>
                    <div className="font-sans text-xs text-ink/50 dark:text-paper/50">{q.domain}</div>
                  </div>
                  <span className={`font-mono text-sm font-medium shrink-0 ml-3 ${scoreColor(q.score)}`}>
                    {Math.round(q.score * 100)}%
                  </span>
                </div>
              ))}
            </div>

            {domainEntries.length > 0 && (
              <>
                <h2 className="font-sans text-sm font-medium text-ink dark:text-paper mb-3">By domain</h2>
                <div className="flex flex-col gap-3">
                  {domainEntries.map(([domain, percent]) => (
                    <div key={domain} className="flex items-center gap-3">
                      <div className="w-24 shrink-0 font-sans text-xs text-ink dark:text-paper truncate">
                        {domain}
                      </div>
                      <div className="flex-1 h-2 rounded-full bg-ink/10 dark:bg-paper/10 overflow-hidden">
                        <div
                          className={`h-full rounded-full ${masteryColor(percent)}`}
                          style={{ width: `${percent}%` }}
                        />
                      </div>
                      <div className="w-10 shrink-0 font-mono text-xs text-ink/70 dark:text-paper/70 text-right">
                        {percent}%
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>

          {/* Right column */}
          <div>
            <h2 className="font-sans text-sm font-medium text-ink dark:text-paper mb-3">
              Proctoring summary
            </h2>
            {report.total_flags === 0 ? (
              <p className="font-sans text-sm text-signal-verified mb-8">
                No flags recorded during this session.
              </p>
            ) : (
              <div className="flex flex-col gap-1.5 mb-8">
                {Object.entries(report.flag_counts).map(([type, count]) => (
                  <div key={type} className="flex items-center justify-between font-sans text-sm">
                    <span className="text-ink/70 dark:text-paper/70 capitalize">{type.replace('_', ' ')}</span>
                    <span className="text-ink dark:text-paper font-mono">{count}</span>
                  </div>
                ))}
              </div>
            )}

            <h2 className="font-sans text-sm font-medium text-ink dark:text-paper mb-3">
              Weak concepts
            </h2>
            {report.weak_concepts.length === 0 ? (
              <p className="font-sans text-sm text-ink/50 dark:text-paper/50">
                No concept gaps found in this session.
              </p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {report.weak_concepts.map((c, i) => (
                  <span
                    key={i}
                    className="px-2.5 py-1 rounded-md bg-signal-contradicted/10 text-signal-contradicted font-sans text-xs"
                  >
                    {c}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>

        <Link
          to="/"
          className="inline-block mt-10 px-4 py-2 rounded-lg border border-ink/15 dark:border-paper/15 text-ink dark:text-paper font-sans text-sm hover:bg-ink/5 dark:hover:bg-paper/5"
        >
          Back to dashboard
        </Link>
      </div>
    </div>
  )
}