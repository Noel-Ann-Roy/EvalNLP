import { useEffect, useState } from 'react'
import { BADGE_IMAGES } from '../lib/badgeImages'
import {
  getMe,
  getQuestions,
  getHistory,
  getActivityHeatmap,
  getActivityStreak,
  getActivityBadges,
  type UserOut,
  type Question,
  type EvaluationHistoryItem,
  type Badge,
} from '../lib/api'
import { generateDefaultAvatar } from '../lib/avatar'
import Heatmap from '../components/Heatmap'
import ProgressRing from '../components/ProgressRing'

const TYPE_COLORS: Record<string, string> = {
  definition: '#4C5FD5',
  compare: '#C68A2E',
  coding: '#2F9E68',
}

const TYPE_LABELS: Record<string, string> = {
  definition: 'Definition',
  compare: 'Compare',
  coding: 'Coding',
}

export default function Stats() {
  const [user, setUser] = useState<UserOut | null>(null)
  const [questions, setQuestions] = useState<Question[]>([])
  const [history, setHistory] = useState<EvaluationHistoryItem[]>([])
  const [heatmap, setHeatmap] = useState<Record<string, number>>({})
  const [streak, setStreak] = useState({ current_streak: 0, max_streak: 0, total_active_days: 0 })
  const [badges, setBadges] = useState<Badge[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([
      getMe(),
      getQuestions(),
      getHistory(),
      getActivityHeatmap(),
      getActivityStreak(),
      getActivityBadges(),
    ])
      .then(([u, q, h, hm, s, b]) => {
        setUser(u)
        setQuestions(q)
        setHistory(h)
        setHeatmap(hm.heatmap)
        setStreak(s)
        setBadges(b.badges)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load stats'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (error || !user) {
    return <div className="p-8 font-sans text-signal-contradicted">{error ?? 'Failed to load'}</div>
  }

  const totalByType: Record<string, number> = {}
  for (const q of questions) {
    totalByType[q.question_type] = (totalByType[q.question_type] ?? 0) + 1
  }

  const uniqueSolvedByType: Record<string, Set<number>> = { definition: new Set(), compare: new Set(), coding: new Set() }
  for (const item of history) {
    if (item.score >= 0.8) {
      uniqueSolvedByType[item.question_type]?.add(item.question_id)
    }
  }

  const totalQuestions = questions.length
  const totalSolved = Object.values(uniqueSolvedByType).reduce((sum, set) => sum + set.size, 0)

  const segments = ['definition', 'compare', 'coding'].map((type) => ({
    value: uniqueSolvedByType[type]?.size ?? 0,
    color: TYPE_COLORS[type],
  }))

  const totalAttempts = history.length

  return (
    <div className="p-8 max-w-4xl">
      <div className="flex items-center gap-4 mb-8">
        <img
          src={user.avatar_data ?? generateDefaultAvatar(user.full_name, user.email)}
          alt="avatar"
          className="w-16 h-16 rounded-full object-cover border border-ink/10 dark:border-paper/10"
        />
        <div>
          <h1 className="font-sans text-xl font-medium text-ink dark:text-paper">
            {user.full_name || user.email}
          </h1>
          <p className="font-sans text-sm text-ink/60 dark:text-paper/60">{user.email}</p>
        </div>
      </div>

      <div className="grid grid-cols-[auto_1fr] gap-8 mb-10">
        <div className="rounded-xl border border-ink/10 dark:border-paper/10 p-6 flex flex-col items-center">
          <ProgressRing segments={segments} total={totalQuestions} solved={totalSolved} />
          <div className="flex gap-4 mt-4">
            {['definition', 'compare', 'coding'].map((type) => (
              <div key={type} className="text-center">
                <div className="font-mono text-sm font-medium" style={{ color: TYPE_COLORS[type] }}>
                  {uniqueSolvedByType[type]?.size ?? 0}/{totalByType[type] ?? 0}
                </div>
                <div className="font-sans text-[10px] text-ink/50 dark:text-paper/50 mt-0.5">
                  {TYPE_LABELS[type]}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-3 gap-4">
          <div className="rounded-xl border border-ink/10 dark:border-paper/10 p-5">
            <div className="font-mono text-2xl text-ink dark:text-paper">{totalAttempts}</div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">total attempts</div>
          </div>
          <div className="rounded-xl border border-ink/10 dark:border-paper/10 p-5">
            <div className="font-mono text-2xl text-signal-verified">{streak.current_streak}</div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">current streak</div>
          </div>
          <div className="rounded-xl border border-ink/10 dark:border-paper/10 p-5">
            <div className="font-mono text-2xl text-ink dark:text-paper">{streak.max_streak}</div>
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mt-1">max streak</div>
          </div>

          <div className="col-span-3 rounded-xl border border-ink/10 dark:border-paper/10 p-5">
            <div className="font-sans text-xs text-ink/50 dark:text-paper/50 mb-3">
              {streak.total_active_days} active days in the past year
            </div>
            <Heatmap data={heatmap} />
          </div>
        </div>
      </div>

      <div>
        <h2 className="font-sans text-lg font-medium text-ink dark:text-paper mb-4">
          Badges ({badges.filter((b) => b.earned).length}/{badges.length})
        </h2>
        <div className="grid grid-cols-4 gap-4">
          {badges.map((badge) => (
            <div
              key={badge.id}
              title={badge.description}
              className={`rounded-xl border p-4 flex flex-col items-center text-center gap-2 ${
                badge.earned
                  ? 'border-accent/30 bg-accent/5'
                  : 'border-ink/10 dark:border-paper/10 opacity-40'
              }`}
            >
                <img
                src={BADGE_IMAGES[badge.id]}
                alt={badge.name}
                className={`w-14 h-14 rounded-full object-cover ${
                  badge.earned ? '' : 'grayscale opacity-40'
                }`}
              />
              <div className="font-sans text-xs font-medium text-ink dark:text-paper">
                {badge.name}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}