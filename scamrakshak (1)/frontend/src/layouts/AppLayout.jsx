import { NavLink, Outlet } from 'react-router-dom'
import { LayoutGrid, MessageSquareText, Image, Link2 } from 'lucide-react'
import BackendStatusBadge from '../components/BackendStatusBadge'
import { BackendHealthProvider } from '../context/BackendHealthContext'
import { useLanguage } from '../hooks/useLanguage'
import { UI_TEXT } from '../data/translations'

export default function AppLayout() {
  const { lang } = useLanguage()
  const t = UI_TEXT[lang]

  const workspaceTools = [
    { to: '/dashboard', label: t.nav.dashboard, icon: LayoutGrid, end: true },
    { to: '/scan/message', label: t.nav.message, icon: MessageSquareText, end: false },
    { to: '/scan/screenshot', label: t.nav.screenshot, icon: Image, end: false },
    { to: '/scan/url', label: t.nav.url, icon: Link2, end: false },
  ]

  return (
    <BackendHealthProvider>
      <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 pb-14">
        {/* Compact Workspace Scanner Strip */}
        <div className="py-3 border-b border-line flex flex-wrap items-center justify-between gap-3">
          <nav
            aria-label={t.nav.workspaceLabel}
            className="flex flex-wrap items-center gap-1 sm:gap-2 font-sans"
          >
            {workspaceTools.map(({ to, label, icon: Icon, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) =>
                  `inline-flex items-center gap-2 min-h-[42px] px-3 rounded text-[14px] font-semibold no-underline transition-colors ${
                    isActive
                      ? 'bg-forest text-white'
                      : 'text-ink/80 hover:bg-surface hover:text-forest'
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" aria-hidden="true" />
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>

          <div className="w-full sm:w-auto">
            <BackendStatusBadge surface="light" />
          </div>
        </div>

        <div className="pt-6 sm:pt-8 lg:pt-10">
          <Outlet />
        </div>
      </div>
    </BackendHealthProvider>
  )
}