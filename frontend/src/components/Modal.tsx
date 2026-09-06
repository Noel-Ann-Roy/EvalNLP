import type { ReactNode } from 'react'

export default function Modal({
  title,
  onClose,
  children,
}: {
  title: string
  onClose: () => void
  children: ReactNode
}) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/40 dark:bg-black/60 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-sm rounded-xl border border-ink/10 dark:border-paper/10 bg-paper dark:bg-ink shadow-xl p-6"
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-sans text-base font-medium text-ink dark:text-paper">{title}</h2>
          <button
            onClick={onClose}
            className="text-ink/40 dark:text-paper/40 hover:text-ink dark:hover:text-paper transition-colors"
          >
            ✕
          </button>
        </div>
        {children}
      </div>
    </div>
  )
}