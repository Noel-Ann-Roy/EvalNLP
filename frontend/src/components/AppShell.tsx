import { NavLink, Outlet } from 'react-router-dom'
import { useTheme } from '../hooks/useTheme'
import iconBoxedDark from '../assets/logo/icon-boxed-dark.svg'
import iconBoxedLight from '../assets/logo/icon-boxed-light.svg'

const navItems = [
  { to: '/', label: 'Dashboard' },
  { to: '/questions', label: 'Questions' },
  { to: '/interview', label: 'Mock interview' },
  { to: '/history', label: 'History' },
  { to: '/roadmap', label: 'Roadmap' },
  { to: '/profile', label: 'Profile' },
]

export default function AppShell() {
  const { theme, toggleTheme } = useTheme()

  return (
    <div className="h-screen flex bg-paper dark:bg-ink text-ink dark:text-paper transition-colors overflow-hidden">
      <aside className="w-60 shrink-0 border-r border-ink/10 dark:border-paper/10 flex flex-col">
        <div className="flex items-center gap-3 px-5 py-6">
          <img
            src={theme === 'dark' ? iconBoxedDark : iconBoxedLight}
            alt="evalnlp"
            className="w-9 h-9"
          />
          <span className="font-sans font-medium text-lg">evalnlp</span>
        </div>

        <nav className="flex-1 px-3 flex flex-col gap-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `px-3 py-2 rounded-lg text-sm font-sans transition-colors ${
                  isActive
                    ? 'bg-accent/10 text-accent font-medium'
                    : 'text-ink/70 dark:text-paper/70 hover:bg-ink/5 dark:hover:bg-paper/5'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="px-5 py-4 border-t border-ink/10 dark:border-paper/10">
          <button
            onClick={toggleTheme}
            className="text-sm font-sans text-ink/60 dark:text-paper/60 hover:text-ink dark:hover:text-paper transition-colors"
          >
            {theme === 'dark' ? 'Light mode' : 'Dark mode'}
          </button>
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto h-screen">
        <Outlet />
      </main>
    </div>
  )
}