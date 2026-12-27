import { NavLink } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

const NAV_ITEMS = [
  { path: '/', label: 'Dashboard', end: true },
  { path: '/cases', label: 'Cases', end: false },
  { path: '/intel', label: 'Intel', end: false },
  { path: '/entities', label: 'Entity Map', end: false },
  { path: '/analytics', label: 'Analytics', end: false },
]

export default function Sidebar() {
  const { user, logout } = useAuth()

  return (
    <aside className="fixed left-0 top-0 h-screen w-[220px] bg-cipher-surface border-r border-cipher-border flex flex-col z-10">
      <div className="px-5 py-6">
        <span className="text-cipher-amber font-mono text-xl font-bold tracking-widest">
          CIPHER
        </span>
      </div>

      <nav className="flex-1 px-3 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map(({ path, label, end }) => (
          <NavLink
            key={path}
            to={path}
            end={end}
            className={({ isActive }) =>
              `block px-3 py-2 rounded text-sm font-medium transition-colors ${
                isActive
                  ? 'text-cipher-amber border-l-2 border-cipher-amber pl-[10px]'
                  : 'text-cipher-secondary hover:text-cipher-primary'
              }`
            }
          >
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="px-5 py-5 border-t border-cipher-border shrink-0">
        <p className="text-cipher-secondary text-xs mb-2 truncate">{user?.username}</p>
        <button
          onClick={logout}
          className="text-cipher-muted text-xs hover:text-cipher-red transition-colors"
        >
          Sign Out
        </button>
      </div>
    </aside>
  )
}
